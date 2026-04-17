import bpy
import webbrowser
from . import utils

class OpenWebLinkOperator(bpy.types.Operator):
    bl_idname = "wm.bs_open_web_link"
    bl_label = "Open Web Link"
    bl_description = 'Opens a web browser to the author\'s specified link'
    link: bpy.props.StringProperty()

    def execute(self, context):
        webbrowser.open(self.link)
        return {'FINISHED'}

class BlendshapeRefreshOperator(bpy.types.Operator):
    bl_idname = "object.bs_refresh_blendshapes"
    bl_label = "Refresh Blendshapes"
    bl_description = 'Scans the source mesh and repopulates the blendshape selection list below'

    def execute(self, context):
        utils.update_blendshape_list(context.scene, context)
        return {'FINISHED'}

class ToggleTransferMaskPaintOperator(bpy.types.Operator):
    bl_idname = "object.bs_toggle_transfer_mask_paint"
    bl_label = "Toggle Transfer Mask Paint"
    bl_options = {'REGISTER', 'UNDO'}
    bl_description = 'Enters Weight Paint mode to manually draw exactly which parts of the target mesh should be deformed'

    def execute(self, context):
        scene = context.scene
        target = scene.bs_target

        if not target:
            self.report({'ERROR'}, "Target object not set!")
            return {'CANCELLED'}

        if not context.active_object:
            context.view_layer.objects.active = target

        transfer_mask_group = utils.ensure_transfer_mask_vertex_group(target)
        context.view_layer.objects.active = target

        if context.active_object and context.active_object.mode == 'WEIGHT_PAINT':
            bpy.ops.object.mode_set(mode='OBJECT')
        else:
            target.vertex_groups.active = target.vertex_groups[transfer_mask_group]
            bpy.ops.object.mode_set(mode='WEIGHT_PAINT')

        return {'FINISHED'}

class ExitPaintModeOperator(bpy.types.Operator):
    bl_idname = "object.bs_exit_paint_mode"
    bl_label = "Exit Paint Mode"
    bl_options = {'REGISTER', 'UNDO'}
    bl_description = 'Returns to standard Object Mode, locking in your painted mask'

    def execute(self, context):
        if context.active_object and context.active_object.mode == 'WEIGHT_PAINT':
            bpy.ops.object.mode_set(mode='OBJECT')

        return {'FINISHED'}

class SelectAllBlendshapesOperator(bpy.types.Operator):
    bl_idname = "object.bs_select_all_blendshapes"
    bl_label = "Select All Blendshapes"
    bl_options = {'REGISTER', 'UNDO'}
    bl_description = 'Changes the checkbox selection state for the blendshapes in the list'

    action: bpy.props.EnumProperty(
        items=[
            ('SELECT', "Select All", ""),
            ('DESELECT', "Deselect All", ""),
            ('INVERT', "Invert Selection", "")
        ]
    )

    def execute(self, context):
        scene = context.scene
        search_str = scene.bs_search_filter.lower()
        
        for item in scene.bs_shape_keys:
            if search_str in item.name.lower():
                if self.action == 'SELECT':
                    item.select = True
                elif self.action == 'DESELECT':
                    item.select = False
                elif self.action == 'INVERT':
                    item.select = not item.select
        return {'FINISHED'}

class BlendshapeAutoFilterOperator(bpy.types.Operator):
    bl_idname = "object.bs_auto_filter_blendshapes"
    bl_label = "Analyze & Auto-Select Blendshapes"
    bl_description = "Calculates proximity to uncheck blendshapes that don't touch the Target mesh"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        source = scene.bs_source
        target = scene.bs_target
        falloff = scene.bs_auto_mask_falloff

        if not source or not target:
            self.report({'ERROR'}, "Source and Target must be set!")
            return {'CANCELLED'}

        if not source.data.shape_keys:
            self.report({'ERROR'}, "Source object has no shape keys!")
            return {'CANCELLED'}

        depsgraph = context.evaluated_depsgraph_get()
        target_eval = target.evaluated_get(depsgraph)

        basis_key = source.data.shape_keys.key_blocks.get("Basis")
        if not basis_key:
            return {'CANCELLED'}

        filtered_count = 0

        for item in scene.bs_shape_keys:
            key_block = source.data.shape_keys.key_blocks.get(item.name)
            if not key_block or key_block.name == "Basis":
                continue

            moved_verts = []
            for i, (v, b) in enumerate(zip(key_block.data, basis_key.data)):
                if (v.co - b.co).length > 0.001:  
                    moved_verts.append(i)

            is_affected = False
            for idx in moved_verts:
                v_world = source.matrix_world @ basis_key.data[idx].co
                v_target_local = target_eval.matrix_world.inverted() @ v_world
                
                hit, loc, norm, face_idx = target_eval.closest_point_on_mesh(v_target_local)
                if hit:
                    dist = (v_target_local - loc).length
                    if dist <= falloff:
                        is_affected = True
                        break  

            if is_affected:
                item.select = True
            else:
                item.select = False
                filtered_count += 1

        self.report({'INFO'}, f"Auto-filtered {filtered_count} irrelevant blendshapes.")
        return {'FINISHED'}

class BlendshapeTransferOperator(bpy.types.Operator):
    bl_idname = "object.bs_transfer_blendshapes"
    bl_label = "Transfer Blendshapes"
    bl_options = {'REGISTER', 'UNDO'}
    bl_description = 'Executes the Surface Deform transfer process using selected blendshapes and settings'

    def execute(self, context):
        scene = context.scene
        target = scene.bs_target
        
        if not scene.bs_source or not target:
            self.report({'ERROR'}, "Source or target object not set!")
            return {'CANCELLED'}

        if not scene.bs_source.data.shape_keys:
            self.report({'ERROR'}, "Source object has no shape keys!")
            return {'CANCELLED'}

        selected_keys = [shape for shape in scene.bs_shape_keys if shape.select]
        if not selected_keys:
            self.report({'ERROR'}, "No blendshapes selected!")
            return {'CANCELLED'}
        
        source = scene.bs_source.copy()
        source.data = scene.bs_source.data.copy()
        context.collection.objects.link(source)

        if context.active_object and context.active_object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        saved_states = utils.save_and_reset_shape_key_states(source)
        saved_states_target = utils.save_and_reset_shape_key_states(target)

        for key in source.data.shape_keys.key_blocks:
            key.value = 0.0

        context.view_layer.objects.active = source

        if scene.bs_use_subdivision:
            subdiv_mod = source.modifiers.new(name="Subdivision Temp", type="SUBSURF")
            subdiv_mod.levels = scene.bs_subdivision_levels
            subdiv_mod.render_levels = scene.bs_subdivision_levels
            if scene.bs_subdivision_type_simple:
                subdiv_mod.subdivision_type = 'SIMPLE'

        if scene.bs_use_displace:
            displace_mod = source.modifiers.new(name="Displace Temp", type="DISPLACE")
            displace_mod.strength = scene.bs_displace_strength
            displace_mod.mid_level = scene.bs_displace_midlevel
            displace_mod.direction = scene.bs_displace_direction
            
            bpy.ops.object.modifier_apply_as_shapekey(keep_modifier=True, modifier=displace_mod.name)
            source.data.shape_keys.key_blocks[-1].name = "Displace Temp"
            source.data.shape_keys.key_blocks[-1].value = 1.0
            source.modifiers.remove(displace_mod)

        utils.ensure_surface_deform_compatibility(source)

        if not target.data.shape_keys:
            target.shape_key_add(name="Basis", from_mix=False)

        if scene.bs_use_auto_mask:
            transfer_mask_group = "AutoProximityMask"
            if transfer_mask_group not in target.vertex_groups:
                target.vertex_groups.new(name=transfer_mask_group)
                
            prox_mod = target.modifiers.new(name="TempAutoMask", type='VERTEX_WEIGHT_PROXIMITY')
            prox_mod.vertex_group = transfer_mask_group
            prox_mod.target = source
            prox_mod.proximity_mode = 'GEOMETRY'
            prox_mod.falloff_type = 'LINEAR'
            prox_mod.min_dist = scene.bs_auto_mask_falloff
            prox_mod.max_dist = 0.0
            
            context.view_layer.objects.active = target
            bpy.ops.object.modifier_apply(modifier=prox_mod.name)
        else:
            transfer_mask_group = utils.ensure_transfer_mask_vertex_group(target)

        surf_mod = target.modifiers.new(name="Surface Deform", type="SURFACE_DEFORM")
        surf_mod.target = source
        surf_mod.vertex_group = transfer_mask_group
        surf_mod.strength = scene.bs_strength
        surf_mod.falloff = scene.bs_falloff

        context.view_layer.objects.active = target
        bpy.ops.object.surfacedeform_bind(modifier=surf_mod.name)

        if not surf_mod.is_bound:
            self.report({'ERROR'}, "Surface Deform binding failed. Check mesh topology.")
            bpy.ops.object.modifier_remove(modifier=surf_mod.name)
            utils.restore_shape_key_states(source, saved_states)
            utils.restore_shape_key_states(target, saved_states_target)
            for ob in context.selected_objects:
                ob.select_set(False)
            source.select_set(True)
            context.view_layer.objects.active = source
            bpy.ops.object.delete()
            return {'CANCELLED'}

        for shape in selected_keys:
            key_name = shape.name
            key_block = source.data.shape_keys.key_blocks.get(key_name)

            if not key_block:
                self.report({'WARNING'}, f"Blendshape '{key_name}' not found, skipping.")
                continue
            
            source_key_name = f"{key_block.name}"
            sync_value = key_block.value 
            key_block.value = 1.0

            if key_name in target.data.shape_keys.key_blocks:
                if scene.bs_override_existing:
                    target.shape_key_remove(target.data.shape_keys.key_blocks[key_name])
                else:
                    key_name += scene.bs_key_suffix

            bpy.ops.object.modifier_apply_as_shapekey(keep_modifier=True, modifier=surf_mod.name)
            target.data.shape_keys.key_blocks[-1].name = key_name

            shape.target_key_name = key_name
            shape.source_key_name = source_key_name
            shape.sync_value = sync_value
            key_block.value = 0.0

        utils.restore_shape_key_states(source, saved_states)
        utils.restore_shape_key_states(target, saved_states_target)

        if scene.bs_use_subdivision:
            source.modifiers.remove(subdiv_mod)

        if scene.bs_use_displace:
            source.shape_key_remove(source.data.shape_keys.key_blocks["Displace Temp"])

        bpy.ops.object.modifier_remove(modifier=surf_mod.name)
        self.report({'INFO'}, f"Successfully transferred {len(selected_keys)} blendshapes.")

        utils.save_target(context.scene, context)

        for ob in context.selected_objects:
            ob.select_set(False)

        source.select_set(True)
        context.view_layer.objects.active = source
        bpy.ops.object.delete()

        return {'FINISHED'}

classes = (
    OpenWebLinkOperator,
    BlendshapeRefreshOperator,
    ToggleTransferMaskPaintOperator,
    ExitPaintModeOperator,
    SelectAllBlendshapesOperator,
    BlendshapeAutoFilterOperator,
    BlendshapeTransferOperator,
)

def register_operators():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister_operators():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
