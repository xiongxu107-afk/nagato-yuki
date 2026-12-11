# Parka art sources, v0.6.30

The torso and hood atlases were created with the built-in image_gen tool. They are sliced and fitted by parka_art.py, then compiled with build_assets.py into nagato_yuki/anim/nagato_green_parka.zip. Character face, hair, proportions and base animation assets come from the existing mod.

## Sources consulted

- https://tips.clip-studio.com/en-us/articles/1676
- https://www.rothco.com/product/rothco-vintage-n-3b-parka?item=9467
- https://tillyandthebuttons.com/blogs/sewing/eden-raincoat-coat-pattern

The drawing tutorial informed seam-based stress folds and variation in fold depth. The parka and sewing references informed placket thickness, pocket construction and the connection between hood and neckline. The user's supplied turnaround sheets remain the garment design reference.

## Torso generation prompt

Create a single transparent production sprite atlas for a Don't Starve Together mod outfit. The attached sheet is a STYLE AND GARMENT reference, especially the olive parka's structure, fur, and folds. Paint ONLY THREE DISCONNECTED SLEEVELESS TORSO CLOTHING PANELS in one horizontal row, FRONT, RIGHT-FACING PROFILE, BACK. No head, no hair, no hands, no arms, no legs, no body skin, no mannequin, no text, no frame, no ground. These are headless and armless paper-doll torso pieces for a 2D puppet game. Each panel depicts the SAME olive-green thick cotton parka, open front with white summer sailor blouse, pale blue sailor collar, burgundy red bow, blue-gray pleated skirt visible beneath. Coat length around knees. Hood DOWN, folded fur-edged hood attached to the neck: show the folded hood clearly in the side and back view. No sleeves at all, cut at shoulder armholes because sleeves are separate game pieces. Match the reference's excellent black ink linework, painterly olive cotton shadows, natural broad creases from shoulder and pocket stress points, stitched seams, layered storm placket, thick flapped angled pockets, worn brass snaps and soft ivory fur lining. Full rich cloth volume, restrained crosshatching and warm shadow depth, NO flat geometric vector fill. Front has two open coat panels with school blouse visible. Strict right-side view is narrow with a broad rear cloth panel and front opening at right edge. Back has center back seam, shoulder yoke and folded hood. Each panel same pixel height, equally spaced in three equal-width columns, empty transparent padding between all panels. Nothing else. Entire canvas genuinely transparent.

## Torso revision prompt

Edit this production CLOTHING sprite atlas. Keep the excellent hand-painted cotton, ink, fur, garment proportions and 3 view ordering. Two precise changes: 1) The exposed inner uniform must be a SUMMER sailor school uniform: white short-sleeve blouse, blue-gray sailor collar, burgundy neck bow, blue-gray pleated skirt. Remove all brown cardigan or vest panels from the front opening and profile opening; show plain white summer blouse there. 2) Expand the atlas into exactly TWO ROWS and THREE COLUMNS of disconnected sleeveless torso pieces, generous transparent separation. TOP ROW front / right-facing profile / back with the hood DOWN folded behind the neck, as now. BOTTOM ROW the identical front / right-facing profile / back body clothing BUT without the folded hood or fur collar at the neck: instead show a low sewn olive neckline with gathers, because a separately animated hood will attach there in the game. No head or raised hood in this atlas at all. The bottom-row back must be uninterrupted coat back from shoulder yoke down, with a neckline connection only, no large folded triangle. All six clothing pieces have the same height, alignment, scale, and silhouette size. Preserve layered flap pockets, brass snaps, hem stitching, thick fabric creases. No arms, no sleeves, no heads, no hands, no mannequin, no legs, no text, no background. Actual transparent background.

## Color revision prompt

Precise production asset color edit of this 3-column 2-row transparent clothing sprite atlas. Preserve EXACTLY the six object silhouettes, their positions and bounding boxes, the two-row-three-column layout and scale, and every black line, cloth crease, seam, button, uniform, bow, skirt and fur detail. Change ONLY the coat cotton material color from golden khaki / yellow-brown to a distinctly muted OLIVE GREEN with representative midtone #727453, shadows dark forest-olive #454e34 and highlights sage-olive #999d71. This must read as a GREEN winter coat. Brass snaps remain warm gold, ivory fur remains cream, blouse remains white, collar and skirt remain blue-gray, bow remains burgundy. Preserve all transparency, including background and internal holes. No background gradient, no shadows outside the objects, no text, no extra objects.

## Hood generation prompt

Generate one transparent production sprite atlas of THREE RAISED HOOD clothing shells matching exactly the olive green cotton parka material and hand-painted ink / fur quality of the supplied clothing atlas. Only hood shells, no heads, hair, faces, bodies or text. Single horizontal row, three equally sized cells: FRONT / STRICT RIGHT-FACING PROFILE / BACK. A hood is sewn from three cloth panels with a crown gusset and a narrowing folded neck attachment. Broad natural fabric planes and seam wrinkles, thick irregular IVORY fluffy fur on the FRONT opening. Important front shape: an upside-down U with a large genuinely TRANSPARENT face opening continuing ALL THE WAY TO THE OPEN BOTTOM, NOT a closed circular ring under the chin. The fur ends separately beside the jaw on left and right; two short fabric tabs taper toward the neck. Profile is a C-shaped shell, its convex crown and back are at LEFT, opening facing RIGHT with no far lip blocking the face. The entire face opening in the profile must be transparent and open to the canvas at the right edge and bottom-right; no dark solid liner occupying that opening. Back is a full olive hood crown tapering at bottom to a narrow neck opening, center seam, three-dimensional folds; no fur visible on rear. Use same muted green #727453, forest olive shadow and ivory fur from reference. Each hood is only mildly taller than wide, stylized oversized puppet head clothing, not a tall wizard hat. Separate all three shells by generous transparent margin. No background, no floor, no display stand, no extra floating fur. TRUE TRANSPARENT BACKGROUND and TRUE TRANSPARENT FACE HOLES.

## v0.6.31 fitting reference

Inspected the installed Lake mod at D:/mine/steam/steamapps/workshop/content/322330/3337737173. Its lake/lake1 headbase artwork fits the hood to the hair silhouette and terminates the lower edge at the nape. This informed the new local head-to-hood fitting. The mod's original artwork is only used for local inspection.

Additional neckline construction references:
- https://tillyandthebuttons.com/collections/patterns/products/eden-coat-jacket-sewing-pattern
- https://tillyandthebuttons.com/blogs/sewing/eden-raincoat-coat-pattern

No new image generation was needed in v0.6.31. The original painted hood atlas is fitted more closely to the character, with lower fabric gathered into the neckline. The hood-up torso standing collar is cropped behind the attachment seam to fix back-view overlap. Hood-down atlas panels and rendered geometry were compared against v0.6.30.

## v0.6.32 connected rear panel

The raised hood rear and coat back are now one continuously painted torso sprite, so the neck joint shares one transform across idle and run frames. The rear headbase hood frame is transparent while this combined panel is active. The old closed hood-bottom outline and separate standing collar were removed. Other views and hood-down assets were compared to v0.6.31 and retained.

Built-in image_gen was used to create back_connected.png from back_join_reference.png with this prompt:

Edit this transparent production game sprite. It is the REAR view of ONE INTEGRAL HOODED OLIVE COTTON COAT, hood raised, sleeves omitted because they animate separately. Fix ONLY the junction between the large raised hood and the narrow body at its bottom. Currently it wrongly looks like a separate hat balanced on a little raised collar. Paint the hood, nape, shoulders and upper back as CONTINUOUS CONNECTED CLOTH. Remove the heavy closed horizontal black lower edge around the bottom of the hood and remove the separate rectangular standing collar/yoke block directly below. Instead extend the hood fabric down through a natural gathered nape into the coat shoulders and upper back, with the center-back stitched seam continuing straight from crown, through nape, all the way to hem. Use several soft tension folds running from the nape into the shoulders, and a subtle sewn neckline attachment line following the shoulder curve, never an open gap or separate floating outline. Keep exact overall sprite silhouette size and proportions, large hood and small body, and preserve the existing olive palette, ink and painted cloth texture, rear coat hem length and cloth below the waist. Keep head/face/hair invisible as rear view. Keep sleeves, arms, hands, legs absent. One single connected clothing shape only. Actual transparent background, no cast shadow, no text, no new objects.


## v0.7.1 crown clearance

Adjusted the editable fitting code in parka_art.py. Raised only the hood crown around the unchanged head (front top allowance 76, side 64, previously 6), with a narrow dark olive lining visible above the hair. Face/hair artwork and their world placement remain unchanged. The combined rear panel stretches only above y=-110, adding 48 world units at the crown; the nape, shoulders, coat body and hem retain their positions. Hood-down symbols are unchanged. No generated repaint was needed for this fitting change.


## 2026-12-11 follow-up: front and side neckline references

User rejected the front/side hood-to-coat transition after v0.7.1. Reference browsing completed with Ego Browser; screenshots are in outputs/hood-references-20261211 outside the repo. This is research only; no additional runtime art revision is claimed here.

- Roman Borg Lined Hooded Parka: https://www.roman.co.uk/teddy-lined-hooded-parka-coat-12018063 . Front photograph shows the hood opening continuing down the neck into the coat opening, with lining visible along the opening. Reference the connected opening, not the quilted body or hairstyle.
- Shop Hearts Faux Sherpa Lined Utility Parka: https://www.shophearts.com/products/faux-sherpa-lined-hooded-utility-parka-jacket . Collar/lining close-up shows shell, facing, inner lining and shoulder seam meeting at the neckline. Reference photograph: https://www.shophearts.com/cdn/shop/products/IMG_0377_2b3fabe7-4d46-4e9c-be9d-dfa1e46e3c02.jpg?v=1572564130&width=1080 .
- AL-1 hood shoulder assembly, side photograph from Standard & Strange: https://standardandstrange.com/cdn/shop/files/RMC-AL-1-HOOD_PARKA-Olive_ONBODY-28.jpg?v=1709342696&width=1280 . This is a hood/shoulder assembly, not a full coat; use only the nape-to-shoulder cloth direction as a construction reference.

Next art revision: remove the closed heavy lower outline that makes the front/side hood read as a separate hat; integrate the lower hood sides with the coat opening and shoulder/nape using an overlapping cloth junction and coherent seam/fold directions. Preserve the requested small crown clearance, original face/hair placement and hood-down version. Do not treat additional global height stretching as a neckline fix. Photo references are for visual study only, not texture imports.


## v0.7.2 continuous front and side panels

Built-in image_gen redrew the raised hood together with the coat front/side as one connected sleeveless panel, using the inspected parka neckline references. Final production atlas is connected_front_side.png; full initial prompt and targeted refinement notes are in PROMPT_CONNECTED_072.md. parka_art.py fits this atlas to torso_hood_up and composites the original unmodified head pixel art into the opening on that same transform, eliminating relative head/hood bob that changed the crown gap during running. The separate raised headbase symbols are transparent. Hood-down, original character build, sleeves/hands, mannequin display and rear raised panel were compared with v0.7.1 and preserved. Idle three-view and native run-loop keyframes rendered; no graphical client review this round.


## v0.7.3 snug opening

User withdrew the crown-clearance requirement and asked to preserve the v0.7.2 exterior silhouette while filling the gap. Built-in image_gen thickened the upper inner fur; final sibling atlas connected_front_side_snug.png, prompt in PROMPT_SNUG_073.md. Side lining is fitted beneath the brim behind the unchanged original crown. Existing long sleeves and cuffs are separate animated sprites and were checked in the assembled native run_loop pose. Original character build and 492 preserved garment frames verified, including sleeves/hands, hood-down version and rear panel. Static three-view and assembled long-sleeve pose renders inspected; graphical client not launched.


## v0.7.4 arrow-marked crown coverage

User supplied an annotated render specifying actual hood/fur occlusion of the front gap and upper-front side hair, rather than dark lining fill. Built-in image_gen produced connected_front_side_covered.png; prompts and refinement record are in PROMPT_COVERED_074.md. Lowered the inside upper brim substantially without moving the character portrait; removed the prior side lining filler. Fitted source torso pixels below row 500 are explicitly restored from the previous atlas to preserve uniform/placket/pockets. Native idle and run-loop keyframes inspected, 492 unchanged sleeve/hand/hood-down/rear frames and base character ZIP verified. Graphical client not launched.

## v0.7.5 upper fur trim

The front crown band is slightly thinner and the side tip sits a little farther left. The previous atlas supplies the panel registration for the new imagegen texture, so that its shorter side tip stays shorter when fitted. See PROMPT_TRIMMED_075.md for the full prompt. Compared all 606 coat frames with v0.7.4 and verified that differences are confined to the upper front and side hood. Inspected assembled idle and run poses.
