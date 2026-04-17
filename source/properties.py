import bpy
from . import utils

class BlendshapeItem(bpy.types.PropertyGroup):
    def update_sync_value(self, context):
        target = context.scene.bs_target # FIXED: proper context lookup instead of generic global singleton
        source = context.scene.bs_source
        if not target or not source:
            return
        source_key_name = self.source_key_name
        target_key_name = self.target_key_name
        
        if target.data.shape_keys and target.data.shape_keys.key_blocks.get(target_key_name) and source.data.shape_keys and source.data.shape_keys.key_blocks.get(source_key_name):
            target_value = self.sync_value
            target.data.shape_keys.key_blocks[target_key_name].value = target_value
            source.data.shape_keys.key_blocks[source_key_name].value = target_value
            
            target.active_shape_key_index = target.data.shape_keys.key_blocks.find(target_key_name)

    name: bpy.props.StringProperty(name="Blendshape Name", description="Name of the blendshape")
    select: bpy.props.BoolProperty(name="Select", default=False, description="Check to include this blendshape in the transfer process")
    sync_value: bpy.props.FloatProperty(name="Sync Value", default=0.0, min=0.0, max=1.0, update=update_sync_value, description="Slider to preview the blendshape on both meshes simultaneously")
    
    target_key_name: bpy.props.StringProperty(name="Target Key Name", default="")
    source_key_name: bpy.props.StringProperty(name="Source Key Name", default="")


classes = (
    BlendshapeItem,
)


def register_properties():
    for cls in classes:
        bpy.utils.register_class(cls)
        
    bpy.types.Scene.bs_search_filter = bpy.props.StringProperty(
        name="Search", description="Filter blendshapes by name", default=""
    )
    bpy.types.Scene.bs_source = bpy.props.PointerProperty(
        type=bpy.types.Object,
        poll=lambda self, object: object.type == 'MESH',
        update=utils.update_blendshape_list, 
        description="The mesh object containing the original shape keys to transfer"
    )
    bpy.types.Scene.bs_target = bpy.props.PointerProperty(
        type=bpy.types.Object,
        poll=lambda self, object: object.type == 'MESH',
        update=utils.update_target, 
        description="The mesh object that will receive the transferred shape keys"
    )
    bpy.types.Scene.bs_shape_keys = bpy.props.CollectionProperty(type=BlendshapeItem)
    bpy.types.Scene.bs_shape_key_index = bpy.props.IntProperty()
    bpy.types.Scene.bs_override_existing = bpy.props.BoolProperty(default=True, description="If the target already has a shape key with exactly the same name, overwrite it instead of creating a duplicate")
    bpy.types.Scene.bs_key_suffix = bpy.props.StringProperty(default="_new", description="Text appended to the generated shape key name on the target object (e.g. _new)")
    bpy.types.Scene.bs_show_advanced = bpy.props.BoolProperty(default=False, description="Toggle visibility of advanced transfer options")
    bpy.types.Scene.bs_show_experimental = bpy.props.BoolProperty(default=False, description="Toggle visibility of experimental pre-processing modifier options")
    bpy.types.Scene.bs_auto_mask_falloff = bpy.props.FloatProperty(
        name="Proximity Falloff", 
        default=0.05, min=0.001, max=1.0, 
        description="Distance threshold to consider a shapekey relevant"
    )
    bpy.types.Scene.bs_use_auto_mask = bpy.props.BoolProperty(
        name="Use Generated Mask",
        default=False,
        description="Limits the Surface Deform transfer to only the generated proximity mask"
    )
    bpy.types.Scene.bs_strength = bpy.props.FloatProperty(default=1.0, min=0.0, max=1.0, description="Strength of the Surface Deform modifier binding transfer")
    bpy.types.Scene.bs_falloff = bpy.props.FloatProperty(default=4.0, min=0.1, max=16.0, description="Falloff distance for the Surface Deform modifier binding")

    bpy.types.Scene.bs_use_subdivision = bpy.props.BoolProperty(default=False, name="Use Subdivision Modifier", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="Adds a temporary Subdivision Surface modifier to the source mesh to increase geometric resolution during transfer")
    bpy.types.Scene.bs_subdivision_type_simple = bpy.props.BoolProperty(default=False, name="Subdivision Type Simple", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="Use Simple subdivision (no smoothing) instead of Catmull-Clark")
    bpy.types.Scene.bs_subdivision_levels = bpy.props.IntProperty(default=1, min=0, max=6, name="Subdivision Levels", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="Number of subdivision iterations to apply to the source mesh")
    bpy.types.Scene.bs_use_displace = bpy.props.BoolProperty(default=False, name="Use Displace Modifier", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="Adds a temporary Displace modifier to push source vertices, sometimes helping with difficult target intersections")
    bpy.types.Scene.bs_displace_strength = bpy.props.FloatProperty(default=0.01, min=0.0, name="Displace Strength", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="The strength/distance of the temporary displacement")
    bpy.types.Scene.bs_displace_midlevel = bpy.props.FloatProperty(default=0.8, min=0.0, max=1.0, name="Displace Midlevel", update=lambda self, context: utils.update_preview_modifiers(context.scene), description="The midlevel baseline for the displacement modifier")
    bpy.types.Scene.bs_displace_direction = bpy.props.EnumProperty(
        name="Displace Direction",
        items=[
            ('X', "X", "Displace along X-axis"),
            ('Y', "Y", "Displace along Y-axis"),
            ('Z', "Z", "Displace along Z-axis"),
            ('NORMAL', "Normal", "Displace along normals")
        ],
        default='NORMAL',
        description="Direction along which the source vertices are pushed during displacement"
    )
    bpy.types.Scene.bs_preview_subdivision = bpy.props.BoolProperty(
        default=False,
        name="Preview Subdivision",
        update=lambda self, context: utils.update_preview_modifiers(context.scene), 
        description="Show the Subdivision Surface modifier in the viewport before transferring"
    )
    bpy.types.Scene.bs_preview_displace = bpy.props.BoolProperty(
        default=False,
        name="Preview Displace",
        update=lambda self, context: utils.update_preview_modifiers(context.scene), 
        description="Show the Displace modifier in the viewport before transferring"
    )

def unregister_properties():
    # Remove properties correctly WITHOUT duplicating or leaking them
    del bpy.types.Scene.bs_search_filter
    del bpy.types.Scene.bs_source
    del bpy.types.Scene.bs_target
    del bpy.types.Scene.bs_shape_keys
    del bpy.types.Scene.bs_shape_key_index
    del bpy.types.Scene.bs_override_existing
    del bpy.types.Scene.bs_key_suffix
    del bpy.types.Scene.bs_show_advanced
    del bpy.types.Scene.bs_show_experimental
    del bpy.types.Scene.bs_auto_mask_falloff
    del bpy.types.Scene.bs_use_auto_mask
    del bpy.types.Scene.bs_strength
    del bpy.types.Scene.bs_falloff

    # Experimental properties cleanup (fixing memory leak where simple type wasn't captured before)
    del bpy.types.Scene.bs_use_subdivision
    del bpy.types.Scene.bs_subdivision_type_simple
    del bpy.types.Scene.bs_subdivision_levels
    del bpy.types.Scene.bs_use_displace
    del bpy.types.Scene.bs_displace_strength
    del bpy.types.Scene.bs_displace_midlevel
    del bpy.types.Scene.bs_displace_direction
    del bpy.types.Scene.bs_preview_subdivision
    del bpy.types.Scene.bs_preview_displace

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
