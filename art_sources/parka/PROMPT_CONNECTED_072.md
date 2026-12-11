# Connected front/side hood redraw v0.7.2

Built-in image_gen, transparent background. Final source: connected_front_side.png.
Reference roles: v0.7.1 rendered character for proportions and garment identity; torso_atlas.png for fabric and summer uniform; Roman parka front and AL-1 shoulder-hood side browser screenshots for neckline construction only. Character head is never generated into production sprites.

## Initial prompt

+Use case: precise-object-edit / production 2D game clothing sprite atlas.
Create TWO isolated clothing sprites in equal-width cells, a single horizontal row: LEFT exact FRONT view, RIGHT exact SIDE view facing RIGHT. Transparent RGBA background. NO text, no labels, no border.
Image 1 is the existing game character for proportions and olive coat identity ONLY. Do not draw the character: NO face, NO hair, NO head, NO skin, NO hands, NO legs. Image 2 is existing olive cloth/folds, summer school uniform and pockets reference. Images 3 and 4 are structural references: a hood joins into an open parka neckline continuously down both front facings and into the shoulder/nape, not a standalone hat.
Each sprite must be ONE continuous sleeveless olive green fur-trimmed HOODED COAT with the hood UP, from crown to short coat hem. The large rounded/tall hood and small torso should keep the chibi proportion of Image 1 (hood exterior about twice the shoulder width and about 55% of total clothing height). Leave a generous HOLLOW, COMPLETELY TRANSPARENT head/face opening in the front hood, extending down to the shirt collar; right-facing side has an open cutout on its right for the absent face. A narrow dark olive inner lining band inside the fur is okay, but the main opening must be transparent, not a painted black oval.
Main correction: redraw the neck junction as continuous fabric. The hood sides extend naturally down past the jaw region into the open front coat facings. No separately outlined little collar, no closed horizontal or V-shaped black bottom edge enclosing a separate hood, no separate floating hood piece, no second collar layered underneath. At the back of the side hood, cloth descends through soft gathers into the upper back/shoulder; the front-facing edge continues into the button placket. Use thin seams and coherent tension folds to show attachment, not a heavy detached outline.
Preserve olive green heavy cotton, cream irregular fur trim around hood opening, brass buttons, two flap pockets, short hem, rich DST-like hand-inked hatching and painted folds from Image 2. Include the same visible white SUMMER sailor blouse, blue-gray sailor collar, burgundy tie and a narrow blue-gray pleated skirt opening inside the FRONT torso; side only a slim glimpse. NO sweater. Sleeves and arms OMITTED (they animate separately), shoulders end at natural armholes, no arm stumps.
The hood should have room above the absent hair, taller and rounder, not flattened or wider than existing.
Both sprites have the same crown baseline and hem baseline, separated by transparent gutter. Sharp production sprite quality, fully visible, genuine alpha background.

## Targeted refinements

The first output incorrectly painted the front head opening white. A precise alpha edit removed the white oval, retaining the fur and dark lining and leaving an actually transparent opening. A final precise edit filled the unwanted side armhole with olive cloth and matching shoulder folds, keeping arms and sleeves separate for animation.

## Runtime fitting

parka_art.connected_panel fits each full hood-and-coat sprite to a continuous torso symbol. The original head artwork is masked into the natural hood opening and composed on the SAME torso transform; original face/hair pixel art and standing placement are retained. This keeps crown clearance stable while running instead of letting a separate head transform bob away from its hood. Front lining is filled behind the original head. Side face stays open. Rear and hood-down assets retain their previous implementation. No reference photo pixels are imported into game textures.
