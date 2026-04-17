#  Rinvo's Blendshape Transfer

Transfer blendshapes (shape keys) from one object to another in Blender using the powerful Surface Deform modifier. Save time when updating meshes, transferring expressions to clothing, or adapting characters!

**Requires Blender 5.1.1+**

##  Features

* **Smart Transfer:** Uses Blender's native Surface Deform modifier to securely bind and transfer shape keys between different meshes.
* **Auto-Mask & Filter:** Automatically detects which blendshapes actually affect the target mesh based on proximity falloff. Uncheck irrelevant shapes to save processing time!
* **Paint Manual Masks:** Jump straight into Weight Paint mode to manually define exactly which parts of your target mesh should receive the deformation.
* **Persistent Selections:** Your selected blendshapes are saved so you can swap targets without losing your choices.
* **Advanced Pre-processing (Experimental):** Optionally apply non-destructive temporary Subdivision Surface or Displace modifiers to the source mesh prior to transfer, to help complex or differing topologies match up better.
* **Search & Filter:** Easily find specific shape keys in large lists.
* **Non-Destructive Override:** Choose whether to overwrite existing shape keys on the target or append them with a suffix (e.g., `_new`).

##  Installation

1. Download the add-on as a `.zip` file.
2. In Blender, go to **Edit > Preferences > Add-ons**.
3. Click the drop-down menu in the top right and select **Install from Disk...**
4. Select the downloaded `.zip` file and click **Install from Disk**.
5. Enable the add-on by ticking the checkbox next to **Rinvo's Blendshape Transfer**.

##  Usage

You can find the Blendshape Transfer panel in the **3D Viewport > Sidebar (Press N) > Blendshape tab**.

1. **Setup Objects:** 
   * Select your **Source** object (the mesh that already has the shape keys).
   * Select your **Target** object (the mesh you want to transfer shape keys to).
2. **Select Blendshapes:**
   * A list of all available shape keys from the Source object will appear.
   * Tick the checkbox next to the ones you want to transfer.
   * *Tip: Use the "Analyze & Filter List" button to automatically deselect shape keys that don't physically intersect with or get close to your Target mesh!*
3. **Refine the Mask (Optional):**
   * If you only want the transfer to affect a specific part of the clothing/mesh, use **Paint Transfer Mask** to jump into weight painting. Lock it in with **Exit Paint Mode**.
4. **Transfer:**
   * Adjust any options (like overriding existing keys, strength, or falloff) in the advanced settings.
   * Click **Transfer Blendshapes**. The add-on will automatically run the binding process and apply the new shape keys to your target mesh.

##  Troubleshooting

* **"Surface Deform binding failed. Check mesh topology."**
  Blender's Surface Deform modifier requires manifold geometry to bind correctly. If your source mesh has extremely bad topology, loose edges, or non-manifold geometry in the area of intersection, the bind may fail.
* **Source/Target missing form list?**
  Ensure both the Source and Target are strictly "Mesh" type objects. I think i prevented those kinds of items from being selected

##  Links and Credits

Author: **Rinvo**
* [Rinvo's Links (Carrd)](https://rinvolinks.carrd.co/)
* [Jinxxy Products](https://jinxxy.com/rinvo/products)
* [Bluesky Profile](https://bsky.app/profile/rinvo.bsky.social)
* [Twitter / X](https://x.com/rinvovrc)

---
*License: SPDX:GPL-3.0-or-later*
