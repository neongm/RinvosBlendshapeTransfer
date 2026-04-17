import bpy
import bmesh

def update_blendshape_list(scene, context):
    """Update the blendshape list based on the selected source object."""
    saved_data = {
        item.name: {
            "select": item.select,
            "target_key_name": item.target_key_name,
            "source_key_name": item.source_key_name,
            "sync_value": item.sync_value,
        }
        for item in scene.bs_shape_keys
    }
    
    scene.bs_shape_keys.clear()
    source = scene.bs_source
    if source and source.data.shape_keys:
        for key in source.data.shape_keys.key_blocks:
            item = scene.bs_shape_keys.add()
            item.name = key.name
            if key.name in saved_data:
                item.select = saved_data[key.name]["select"]
                if(scene.bs_target and scene.bs_target.data.shape_keys and key.name in scene.bs_target.data.shape_keys.key_blocks):
                    item.target_key_name = saved_data[key.name]["target_key_name"]
                    item.source_key_name = saved_data[key.name]["source_key_name"]
                    item.sync_value = saved_data[key.name]["sync_value"]
            else:
                item.select = False

def load_target(scene, context):
    """Load saved data from the target object when it changes."""
    # Preserve current selection state to persist across target changes
    curr_select = {item.name: item.select for item in scene.bs_shape_keys}

    target = scene.bs_target
    if not target:
        scene.bs_shape_keys.clear()
        source = scene.bs_source
        if source and source.data.shape_keys:
            for key in source.data.shape_keys.key_blocks:
                item = scene.bs_shape_keys.add()
                item.name = key.name
                item.select = curr_select.get(key.name, False)
        return

    if "bs_saved_data" not in target:
        scene.bs_shape_keys.clear()
        source = scene.bs_source
        if source and source.data.shape_keys:
            for key in source.data.shape_keys.key_blocks:
                item = scene.bs_shape_keys.add()
                item.name = key.name
                item.select = curr_select.get(key.name, False)
        return

    saved_data = target["bs_saved_data"]
    scene.bs_shape_keys.clear()
    source = scene.bs_source

    if source and source.data.shape_keys:
        for key in source.data.shape_keys.key_blocks:
            item = scene.bs_shape_keys.add()
            item.name = key.name

            if key.name in curr_select:
                item.select = curr_select[key.name]
            else:
                item.select = saved_data[key.name].get("select", False) if key.name in saved_data else False

            if key.name in saved_data and target.data.shape_keys and key.name in target.data.shape_keys.key_blocks:
                item.target_key_name = saved_data[key.name]["target_key_name"]
                item.source_key_name = saved_data[key.name]["source_key_name"]
                item.sync_value = saved_data[key.name].get("sync_value", key.value)
            else:
                item.target_key_name = ""
                item.source_key_name = ""
                item.sync_value = key.value

    for item in scene.bs_shape_keys:
        if item.name not in saved_data:
            item.target_key_name = ""
            item.source_key_name = ""
            
            # FIXED: explicitly grabbing the current key block via name instead of leaked variable
            key_block = source.data.shape_keys.key_blocks.get(item.name)
            if key_block:
                item.sync_value = key_block.value
            else:
                item.sync_value = 0.0

def save_target(scene, context):
    """Save the current state of the blendshape list to the target object."""
    if scene.bs_target:
        current_data = {
            item.name: {
                "select": item.select,
                "target_key_name": item.target_key_name,
                "source_key_name": item.source_key_name,
                "sync_value": item.sync_value,
            }
            for item in scene.bs_shape_keys
        }
        scene.bs_target["bs_saved_data"] = current_data

def update_target(scene, context):
    """Update the target object and load saved data if available."""
    load_target(scene, context)

def save_and_reset_shape_key_states(source):
    """Save the current values of all shape keys on the source object and reset them."""
    states = {}
    if source and source.data.shape_keys:
        for key in source.data.shape_keys.key_blocks:
            states[key.name] = key.value
            key.value = 0.0
    return states

def restore_shape_key_states(source, states):
    """Restore the values of shape keys on the source object."""
    if source and source.data.shape_keys:
        for key in source.data.shape_keys.key_blocks:
            if key.name in states:
                key.value = states[key.name]

def ensure_transfer_mask_vertex_group(target):
    """Ensure the target object has a BlendshapeTransferMask vertex group."""
    if "BlendshapeTransferMask" not in target.vertex_groups:
        transfer_mask_group = target.vertex_groups.new(name="BlendshapeTransferMask")
        for vertex in target.data.vertices:
            transfer_mask_group.add([vertex.index], 1.0, 'REPLACE')
    return "BlendshapeTransferMask"

def ensure_surface_deform_compatibility(obj):
    """Simply triangulate the input object"""
    bmo = bmesh.new()
    bmo.from_mesh(obj.data)

    bmesh.ops.triangulate(bmo, faces=bmo.faces[:])

    nonmanifold = []
    for edge in bmo.edges:
        if not edge.is_manifold:
            nonmanifold.append(edge)

    if nonmanifold:
        bmesh.ops.split_edges(bmo, edges=nonmanifold)

    bmo.to_mesh(obj.data)
    bmo.free()

def update_preview_modifiers(scene):
    source = scene.bs_source

    if not source:
        return

    to_remove = [mod for mod in source.modifiers if mod.name.startswith("Preview_")]
    for mod in to_remove:
        source.modifiers.remove(mod)

    if scene.bs_preview_subdivision and not scene.bs_use_subdivision:
        scene.bs_preview_subdivision = False
    if scene.bs_preview_displace and not scene.bs_use_displace:
        scene.bs_preview_displace = False

    if scene.bs_preview_subdivision:
        subdiv_mod = source.modifiers.new(name="Preview_Subdivision", type="SUBSURF")
        subdiv_mod.levels = scene.bs_subdivision_levels
        subdiv_mod.render_levels = scene.bs_subdivision_levels
        if scene.bs_subdivision_type_simple:
            subdiv_mod.subdivision_type = 'SIMPLE'

    if scene.bs_preview_displace:
        displace_mod = source.modifiers.new(name="Preview_Displace", type="DISPLACE")
        displace_mod.strength = scene.bs_displace_strength
        displace_mod.mid_level = scene.bs_displace_midlevel
        displace_mod.direction = scene.bs_displace_direction
