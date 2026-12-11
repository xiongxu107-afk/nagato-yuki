# v0.7.4 marked-region occlusion

Built-in image_gen, transparent-background mode. Final source: connected_front_side_covered.png. Reference: the user's annotated three-view image (Desktop/ChatGPT 图像 2026年12月11日 23_42_19.png) and the v0.7.3 source atlas.

## Initial prompt

+Precise production sprite edit. Image 1 is the user's annotated assembled character: the BLACK ARROWS mark exactly the upper forehead/crown area that MUST BE COVERED BY THE HOOD'S FUR BRIM. Image 2 is the two-cell atlas to edit, front on left, right-facing side on right.
The last edit failed because it left a visible dark band in FRONT and a tall air wedge above exposed purple hair in SIDE. Do a CLEAR, SUBSTANTIAL inward extension of the cream fur brim over those regions. FRONT: lower the upper INSIDE boundary of the fur-trimmed opening by about 70 source pixels, so cream fur occupies the band previously left between the upper fur and the character's crown and overlaps the top of the hair. SIDE: lower and curve the front half of the fur brim downward by about 110 source pixels, covering the indicated upper-front hair area; the brim should wrap over the crown instead of hovering above the forehead like a visor.
Keep the OUTSIDE silhouette, tall hood shape, exterior crown height, width, connected neckline and coat torso identical. You are thickening/turning the upper fur inward, not moving the whole hood downward. Keep eyes, face and lower bangs area open and transparent; do not draw any head, hair, skin or face into the atlas. Do NOT fill with black/green shadow only: actual cream fur-trimmed hood material must occlude the marked hair. Upper inner lining must be covered by fur at the center of the front, no visible dark horizontal gap band. Keep lower two-thirds opening, torso, pockets, brass buttons, summer school uniform, all folds unchanged. Arms/sleeves remain separate components outside this atlas. No arrows/markings or text in output. Same two-cell atlas layout, true transparent background and face openings.

## Refinements

The first output had a damaged alpha background and was discarded. A second tool edit repaired only exterior/head-opening transparency while preserving thickened fur. The final edit targeted only the right-side brim, extending its front inner end another 60-80 source pixels downward, keeping the exterior and front sprite fixed and the eye/lower bangs open.

## Integration and invariants

The previous side dark-lining filler was removed: actual fur now occludes the marked crown/upper-front hair. parka_art.fitted_panel handles the same atlas geometry; connected_panel retains exact v0.7.3 torso pixels below output row 500. Front floodfill seed moved safely inside the now-smaller face opening. Original face/hair art and placement, existing long sleeves/cuffs, hood-down version and rear panel remain. Face is clipped only where the new opaque fur covers the marked hair. No user annotations appear in production textures.
