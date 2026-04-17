import bpy

class UI_UL_BlendshapeList(bpy.types.UIList):
    def filter_items(self, context, data, propname):
        items = getattr(data, propname)
        flt_flags = []
        flt_neworder = []
        search_str = context.scene.bs_search_filter.lower()
        
        for item in items:
            if search_str in item.name.lower():
                flt_flags.append(self.bitflag_filter_item)
            else:
                flt_flags.append(0)
                
        return flt_flags, flt_neworder

    def draw_item(self, context, layout, data, item, icon, active_data, active_prop):
        row = layout.row()
        row.label(text=item.name, icon='SHAPEKEY_DATA')

        if(item.target_key_name != ""):
            row.scale_x = 0.6
            row.label(text="", icon='LINKED')
            row.prop(item, "sync_value", text="", slider=True)
        else:
            row.scale_x = 0.6
            row.label(text="", icon='BLANK1')
            source = context.scene.bs_source
            source_key_block = (
                source.data.shape_keys.key_blocks.get(item.name)
                if source and source.data.shape_keys
                else None
            )
            if source_key_block:
                row.prop(source_key_block, "value", text="", slider=True)
        row.scale_x = 1
        row.prop(item, "select", text="", icon='CHECKBOX_HLT' if item.select else 'CHECKBOX_DEHLT')

class BlendshapeTransferPanel(bpy.types.Panel):
    bl_label = "Blendshape Transfer"
    bl_idname = "VIEW3D_PT_blendshape_transfer"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Blendshape'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        box = layout.box()
        box.label(text="Source and Target Selection")
        box.prop(scene, "bs_source", text="Source")
        box.prop(scene, "bs_target", text="Target")

        box = layout.box()
        label_row = box.row()
        label_row.label(text="Blendshape List")
        label_row.operator("object.bs_refresh_blendshapes", text="Refresh")

        search_row = box.row(align=True)
        search_row.prop(scene, "bs_search_filter", text="", icon='VIEWZOOM')
        
        sel_row = box.row(align=True)
        sel_op = sel_row.operator("object.bs_select_all_blendshapes", text="Select All")
        sel_op.action = 'SELECT'
        desel_op = sel_row.operator("object.bs_select_all_blendshapes", text="None")
        desel_op.action = 'DESELECT'
        inv_op = sel_row.operator("object.bs_select_all_blendshapes", text="Invert")
        inv_op.action = 'INVERT'
        
        box.template_list(
            "UI_UL_BlendshapeList", "blendshape_list",
            scene, "bs_shape_keys",
            scene, "bs_shape_key_index",
            rows=6
        )

        auto_box = layout.box()
        auto_box.label(text="Auto-Mask & Filter", icon='MOD_VERTEX_WEIGHT')
        
        row = auto_box.row()
        row.prop(scene, "bs_auto_mask_falloff", text="Proximity Falloff")
        
        auto_box.operator("object.bs_auto_filter_blendshapes", text="Analyze & Filter List", icon='VIEWZOOM')
        auto_box.prop(scene, "bs_use_auto_mask", text="Use Generated Mask on Transfer")

        paint_box = layout.box()
        paint_box.label(text="Manual Override")
        if context.active_object and context.active_object.mode == 'WEIGHT_PAINT':
            paint_box.operator("object.bs_exit_paint_mode", text="Exit Paint Mode", icon='X')
        else:
            paint_box.operator("object.bs_toggle_transfer_mask_paint", text="Paint Transfer Mask", icon='BRUSH_DATA')

        box = layout.box()
        box.label(text="Options")
        box.prop(scene, "bs_override_existing", text="Override Existing Shape Keys")
        
        if not scene.bs_override_existing:
            box.prop(scene, "bs_key_suffix", text="Suffix")

        advanced_box = box.box()
        advanced_box.prop(
            scene, "bs_show_advanced",
            text="Advanced Options",
            icon='TRIA_DOWN' if scene.bs_show_advanced else 'TRIA_RIGHT'
        )
        if scene.bs_show_advanced:
            advanced_box.prop(scene, "bs_strength", text="Strength")
            advanced_box.prop(scene, "bs_falloff", text="Falloff")

        experimental_box = box.box()
        experimental_box.prop(
            scene, "bs_show_experimental",
            text="Pre-Processing Modifiers",
            icon='TRIA_DOWN' if scene.bs_show_experimental else 'TRIA_RIGHT'
        )
        if scene.bs_show_experimental:
            experimental_box.label(text="These settings could help. Experimental.")

            subdivision_box = experimental_box.box()
            subdivision_box.prop(scene, "bs_use_subdivision", text="Use Subdivision Modifier")
            if scene.bs_use_subdivision:
                subdivision_box.prop(scene, "bs_subdivision_levels", text="Subdivision Levels")
                subdivision_box.prop(scene, "bs_subdivision_type_simple", text="Simple Subdivision")
                subdivision_box.prop(scene, "bs_preview_subdivision", text="Preview Subdivision")

            displacement_box = experimental_box.box()
            displacement_box.prop(scene, "bs_use_displace", text="Use Displace Modifier")
            if scene.bs_use_displace:
                displacement_box.prop(scene, "bs_displace_strength", text="Displace Strength")
                displacement_box.prop(scene, "bs_displace_midlevel", text="Displace Midlevel")
                displacement_box.prop(scene, "bs_displace_direction", text="Displace Direction")
                displacement_box.prop(scene, "bs_preview_displace", text="Preview Displace")

        button_box = layout.box()
        button_box.operator("object.bs_transfer_blendshapes", text="Transfer Blendshapes", icon='ARROW_LEFTRIGHT')

class AuthorLinksPanel(bpy.types.Panel):
    bl_label = "Author Links"
    bl_idname = "VIEW3D_PT_author_links"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Blendshape'

    def draw(self, context):
        layout = self.layout
        link_box = layout.box()
        link_box.label(text="Author: Rinvo, hope its gonna be useful:3")
        row = link_box.row(align=True)
        row.operator("wm.bs_open_web_link", text="More Links").link = "https://rinvolinks.carrd.co/"
        row.operator("wm.bs_open_web_link", text="Jinxxy").link = "https://jinxxy.com/rinvo/products"
        row.operator("wm.bs_open_web_link", text="Bluesky").link = "https://bsky.app/profile/rinvo.bsky.social"
        row.operator("wm.bs_open_web_link", text="Twitter").link = "https://x.com/rinvovrc"

classes = (
    UI_UL_BlendshapeList,
    BlendshapeTransferPanel,
    AuthorLinksPanel,
)

def register_ui():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister_ui():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
