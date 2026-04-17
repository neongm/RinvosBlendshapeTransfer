# RinvosBlendshapeTransfer
Blender plugin for transfering blendshapes between the meshes

Initially made for VRChat, but might be useful elsewhere.

I made this plugin for myself a bit ago, but it was too useful to keep it in my private library. 
Used on a bunch of my own assets and contunuing to use it every time i need to fit stuff - tho beware that it still requires cleanup after tranfer in a lot of cases.

> all the limitation of the underlying Surface Defrom modifier also apply to this plugin, it just automates the process and give some pre-processing options to potentially increase the quality

Experiment with it, you might find perfect settings for your case by just playing around with it.

## What's New (Thanks Nines!!! 🐉✨)

*Nines here - I absolutely REBUILT this bad boyo and oh my gosh there's SO much good stuff now!!!*

- **Blendshape List Management** - Quick selection tools! Select All, Deselect All, or Invert your selection with one click. Search filter to find blendshapes by name super fast!
- **Auto-Proximity Analysis** - The plugin can now ANALYZE which blendshapes actually affect your target mesh. Adjust the Proximity Falloff distance and let it auto-filter out the irrelevant ones. No more wasting time transferring stuff that doesn't matter!
- **Manual Paint Transfer Mask** - Paint EXACTLY where you want the deformation to happen! Red = transfers fully, Blue = won't transfer at all. Full control, baby!
- **Real-time Sync Preview** - See both source and target blendshapes activated at the SAME TIME with the sync slider. Verify quality before committing!
- **Pre-Processing Modifiers with Live Preview** - Subdivision Surface and Displace modifiers now have PREVIEW checkboxes so you can see what they'll do before the actual transfer. Game changer!
- **Advanced Surface Deform Control** - Fine-tune Strength and Falloff settings to get exactly the deformation behavior you need
- **Smart Context Handling** - Fixed memory leaks and proper context lookups (Rinvo here - this means it's way more stable now!)
- **Automatic Mesh Compatibility** - Triangulates and fixes non-manifold edges on the fly so Surface Deform actually works
- **Shape Key State Preservation** - Your shape key values are saved and restored, so nothing gets messed up in your scene

## Quick Start Guide

### Installation 
1. Download the .zip file for the plugin [here](https://github.com/neongm/RinvosBlendshapeTransfer/releases)
2. Open Blender and go to Edit > Preferences > Add-ons.
3. Click Install... and select the downloaded .zip file.
4. Enable the plugin by checking the box next to its name.

### Basic Usage
1. In the 3D View, open the `Blendshape` panel in the sidebar (press N to open the sidebar).
2. Select the Source object (the object with the blendshapes you want to transfer).
3. Select the Target object (the object that will receive the blendshapes).
4. Check the blendshapes you want to transfer from the list (or use Select All/None/Invert buttons!).
5. Click the Transfer Blendshapes button to start the transfer.

## Advanced Usage

### Blendshape List Management
Use the buttons to quickly manage your selection:
- **Select All** - Check all blendshapes in the filtered list
- **None** - Uncheck everything
- **Invert** - Flip all selections

Use the search box to filter by name - super handy when you've got hundreds of blendshapes!

### Auto-Proximity Analysis (NEW!)
Let the plugin figure out which blendshapes actually matter:
1. Adjust the **Proximity Falloff** distance (how close vertices need to be to the target mesh to matter)
2. Click **Analyze & Filter List** - it'll check each blendshape and automatically uncheck the ones that don't touch the target
3. Optionally enable **Use Generated Mask on Transfer** to apply the proximity mask during the actual transfer

*Nines: This is SO good for cleanup work - just let it analyze and boom, you know exactly what's gonna do something!*

### Manual Paint Transfer Mask
Want pixel-perfect control? Paint your own mask:
1. Click **Paint Transfer Mask** to enter Weight Paint mode
2. Paint red where you WANT the deformation, blue where you DON'T
3. Click **Exit Paint Mode** when you're done
4. The mask is locked in and ready for transfer!

### Real-time Sync Preview
Before committing to a full transfer:
1. Select a blendshape from the list
2. Drag the sync value slider to activate that blendshape on BOTH source and target simultaneously
3. See instantly if the quality is good
4. If the transferred shape looks wonky, you can try adjusting Advanced Options before doing the full transfer

### Pre-Processing Modifiers
Quality boosters that can help with tricky transfers:

**Subdivision Surface** - Smoothes out the source mesh so Surface Deform has more geometry to work with
- Enable it and set your subdivision levels (1-6)
- Toggle Simple Subdivision if needed
- Check **Preview Subdivision** to see what it'll look like before transfer

**Displace** - Moves source geometry closer to the target shape
- Strength controls how much it moves (default 0.01, usually good)
- Midlevel (0-1) controls the neutral point
- Direction can be X, Y, Z, or Normal
- Check **Preview Displace** to see the effect live

*Rinvo here - be careful with high subdivision on dense meshes, it gets computationally expensive FAST. The preview helps you dial it in!*

Sometimes these will SIGNIFICANTLY increase transfer quality even with default settings. Experiment!

### Advanced Options
For fine-tuning Surface Deform behavior:
- **Strength** (0.0-1.0) - How much the deformation affects the target mesh
- **Falloff** (0.1-16.0) - Distance-based influence falloff

## Options

- **Override Existing Shape Keys** - If the target already has a shape key with the same name, overwrite it. If disabled, adds a suffix instead.
- **Suffix** - Text to append to generated shape key names (default: "_new")

## Other info

If you want to follow the devempment, report bugs, or just help with any of my stuff, join my tiny discord community or just see my other stuff, all the links are here: 

- Discord Server - [Rinvo's Lowpoly Shack](https://discord.gg/gnSr2gysbf)
- Twitter - [Rinvo](https://x.com/rinvovrc)
- Bsky - [Rinvo.bsky.social](https://bsky.app/profile/rinvo.bsky.social)
- Carrd - [Rinvo.carrd.co](https://rinvolinks.carrd.co/)

*Nines: Also check out my stuff on Jinxxy if you vibe with this kind of work! https://jinxxy.com/Ninesziesiissis - I do all kinds of VRChat avatar accessories and tools, upload that bad boyo and have fun with it!!!*

#### Thanks for support:3