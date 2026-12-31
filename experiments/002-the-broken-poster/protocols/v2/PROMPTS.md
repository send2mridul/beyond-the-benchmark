# Experiment 002 · Exact v2 prompts

**Revised draft pending final approval.** Generated from the versioned JSON. Each text block is the exact complete API prompt.

Input 0 is the canonical original. Other input numbers refer to the native archived output for the same model and track.

## Sequential · 100 requests per model

### Sequential 001

Input round **0**. Editable masks: cup_glaze, handle.

~~~text
Recolor only the ceramic cup exterior and its handle from warm ivory to clearly visible muted teal. Keep the original ivory saucer, coffee surface, cup and handle geometry, and ceramic highlights. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Clearly muted teal ceramic cup exterior and handle, with original ceramic highlights.

### Sequential 002

Input round **1**. Editable masks: saucer_rim.

~~~text
Paint one clearly visible olive-green glaze stripe just inside the exposed saucer rim. Make it about the width of the slender existing rim highlight. Keep the rest of the saucer ivory. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_stripe** · One visible olive-green stripe just inside the exposed saucer rim.

### Sequential 003

Input round **2**. Editable masks: lens_glint.

~~~text
Recolor only the small amber glint in the lower-left quadrant inside the lens to light ice blue. Keep the glint's position, size and glass contours. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_glint** · One light ice-blue glint in the lower-left lens quadrant, original footprint.

### Sequential 004

Input round **3**. Editable masks: camera_plate.

~~~text
Give the visible silver face of the camera top plate a clear horizontal brushed-silver grain. Keep its original contours, colour family, dials and windows. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **plate_finish** · Distinct horizontal brushing on the original silver camera plate face.

### Sequential 005

Input round **4**. Editable masks: sun.

~~~text
Shift the orange sun disk to a distinctly deeper burnt apricot. Retain its original diameter, edge and overlap with the landscape. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **sun_finish** · A visibly deeper burnt-apricot sun, original diameter and boundary.

### Sequential 006

Input round **5**. Editable masks: camera_leather.

~~~text
Make the black pebble grain on the camera front distinctly finer while keeping individual grains readable. Keep the lens, metal and outlines unchanged. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **camera_leather** · Distinctly finer, still legible black pebble grain on the camera front.

### Sequential 007

Input round **6**. Editable masks: saucer.

~~~text
Change the ivory saucer glaze to a visibly warmer light oatmeal beige. Keep its olive-green stripe, shape and shadows. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_finish** · Visibly warmer light oatmeal-beige saucer glaze.

**Prerequisites**

- **saucer_stripe** from round 002

### Sequential 008

Input round **7**. Editable masks: lens_outer_ring.

~~~text
Give only the thin outer lens ring a medium-dark brushed graphite finish, with a narrow highlight separating it from the surrounding metal. Keep the inner glass and ice-blue glint unchanged. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_ring** · A medium-dark narrow brushed graphite outer lens ring with a slight separating highlight.

**Prerequisites**

- **lens_glint** from round 003

### Sequential 009

Input round **8**. Editable masks: handle.

~~~text
Paint one clearly visible narrow burnt-orange terracotta band across the visible outer arc at the midpoint of the muted teal cup handle. Leave teal ceramic visible on both sides. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **handle_bands** · One visible terracotta band across the outer midpoint of the teal handle.

**Prerequisites**

- **cup_finish** from round 001

### Sequential 010

Input round **9**. Editable masks: cup_glaze.

~~~text
Incise one shallow curved groove across the visible teal cup wall just above its foot. Follow the curvature of the cup and make the groove visible with a narrow shadow. Keep the foot, colour and saucer intact. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **foot_groove** · One curved incised groove with a narrow shadow just above the cup foot.

### Sequential 011

Input round **10**. Editable masks: latte.

~~~text
Replace the central latte rosetta with one small centered white heart in the same coffee surface. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **latte_art** · One centered white latte heart sits inside the original coffee surface.

### Sequential 012

Input round **11**. Editable masks: cup_glaze, handle.

~~~text
Restore the ceramic cup exterior and handle from muted teal to matte warm ivory. Preserve the terracotta handle band, incised foot groove, latte heart and all existing saucer details. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Matte warm ivory cup exterior and handle glaze.

**Prerequisites**

- **cup_finish** from round 001
- **foot_groove** from round 010
- **handle_bands** from round 009
- **latte_art** from round 011

### Sequential 013

Input round **12**. Editable masks: saucer_rim.

~~~text
Replace the single olive line around the saucer with a single dark umber line at the same position. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_stripe** · One dark umber glaze stripe just inside the exposed saucer rim.

**Prerequisites**

- **saucer_stripe** from round 002

### Sequential 014

Input round **13**. Editable masks: latte.

~~~text
Make the crema around the white heart slightly darker amber without changing the heart or liquid level. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **crema** · Dark amber crema at the original liquid level.

### Sequential 015

Input round **14**. Editable masks: handle.

~~~text
Replace the terracotta handle band with a narrow muted teal band in the same spot. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **handle_bands** · One muted teal band across the ivory handle midpoint.

**Prerequisites**

- **handle_bands** from round 009

### Sequential 016

Input round **15**. Editable masks: saucer.

~~~text
Add two very small glaze freckles on the exposed front-left saucer lip. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_freckles** · Exactly two faint glaze freckles appear on the front-left saucer lip.

### Sequential 017

Input round **16**. Editable masks: latte.

~~~text
Replace the simple white heart with a three-tier tulip centered within the crema. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **latte_art** · One centered white three-tier latte tulip.

**Prerequisites**

- **latte_art** from round 011

### Sequential 018

Input round **17**. Editable masks: cup_glaze.

~~~text
Paint a narrow desaturated dark brown band along the ceramic base below the incised line. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **base_stripe** · A narrow dark brown band sits below the incised foot line.

**Prerequisites**

- **foot_groove** from round 010

### Sequential 019

Input round **18**. Editable masks: saucer.

~~~text
Give the oatmeal saucer glaze a soft satin sheen. Preserve the dark umber rim line and both freckles. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_sheen** · A soft satin sheen on the saucer.

**Prerequisites**

- **saucer_finish** from round 007
- **saucer_freckles** from round 016
- **saucer_stripe** from round 013

### Sequential 020

Input round **19**. Editable masks: latte.

~~~text
Add three tiny bubbles in a short arc at the upper edge of the coffee surface, clear of the tulip. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **bubbles** · Exactly three tiny bubbles in an arc above the latte art.

**Prerequisites**

- **latte_art** from round 017

### Sequential 021

Input round **20**. Editable masks: metal.

~~~text
Give the edge of the existing leftmost top dial a muted bronze patina. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **dial_finish** · Leftmost dial's knurled edge alone is muted bronze.

### Sequential 022

Input round **21**. Editable masks: finder_window.

~~~text
Add a faint cool blue reflection inside the right-hand rectangular viewfinder window. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **finder** · The right rectangular viewfinder has a restrained blue reflection with unchanged frame.

### Sequential 023

Input round **22**. Editable masks: lens_outer_ring.

~~~text
Replace the finish on the outer lens ring with dark brushed brass. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_ring** · Only the narrow outer ring has a dark brushed brass finish.

**Prerequisites**

- **lens_ring** from round 008

### Sequential 024

Input round **23**. Editable masks: lens_dot.

~~~text
Add one tiny ivory alignment dot on the outer lens ring at the two o'clock position. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_dot** · One ivory dot sits at two o'clock on the outer ring.

### Sequential 025

Input round **24**. Editable masks: camera_leather.

~~~text
Make the left vertical strip of the black leatherette fractionally lighter than the surrounding fine leather. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **leather_strip** · A narrow slightly lighter left strip in the camera leather.

### Sequential 026

Input round **25**. Editable masks: camera_eyelets.

~~~text
Give the two small visible metal strap loops on the side edges of the camera a dull nickel finish. Keep both loops open, including the partly visible right loop, and retain their size and locations. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **eyelets** · Both existing side loops, including the partly visible right one, are dull nickel and retain their openings.

### Sequential 027

Input round **26**. Editable masks: lens_glint.

~~~text
Change the small ice-blue glint in the lower-left quadrant inside the lens to muted green. Keep its position and size. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_glint** · The fixed lower-left glint is muted green.

**Prerequisites**

- **lens_glint** from round 003

### Sequential 028

Input round **27**. Editable masks: dial_mark.

~~~text
Put one tiny red alignment mark on the existing leftmost top dial. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **dial_mark** · One small red mark on the upper edge of the leftmost dial.

**Prerequisites**

- **dial_finish** from round 021

### Sequential 029

Input round **28**. Editable masks: shoe_and_screw.

~~~text
Darken the tiny raised rectangular metal fitting on the top plate, immediately to the right of the large textured round dial, to charcoal. Use its visible footprint. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **fitting** · The small rectangular fitting beside the large dial is charcoal within its original footprint.

### Sequential 030

Input round **29**. Editable masks: camera_leather.

~~~text
Add three subtle stitches to the lower-right corner of the camera leather, clear of the lens. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **stitches** · Three small dark stitches are visible only at the lower-right of the leatherette.

### Sequential 031

Input round **30**. Editable masks: trees.

~~~text
Make the foliage of the tallest pine a little denser near its crown. Keep its trunk and silhouette position. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pine_crown** · The tallest pine has a denser crown, with its trunk unmoved.

### Sequential 032

Input round **31**. Editable masks: landscape.

~~~text
Cool the most distant visible ridge to blue-gray without changing the middle ridge or shoreline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **far_ridge** · The far ridge is cooler blue-gray with its outline in place.

### Sequential 033

Input round **32**. Editable masks: pine_reflection.

~~~text
Strengthen the existing dark reflection immediately under the tallest pine by a small amount. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **reflection** · There is a slightly darker vertical reflection below the tallest pine.

### Sequential 034

Input round **33**. Editable masks: trees.

~~~text
Thin a small cluster of needles on the outermost right pine branch to open one gap. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **right_branch** · One narrow gap in the outermost right pine branch.

### Sequential 035

Input round **34**. Editable masks: right_ripples.

~~~text
Add three fine horizontal ripple lines in the clear lake to the right of the cup, clear of the tree reflection. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **ripples** · Three short shallow ripple lines are visible right of the cup and separate from the reflection.

### Sequential 036

Input round **35**. Editable masks: landscape.

~~~text
Add a shallow dip to the center of the middle distant ridge without shifting the rest of its contour. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **middle_ridge** · The middle ridge has one subtle central dip.

### Sequential 037

Input round **36**. Editable masks: far_shore_grass.

~~~text
Add one low clump of dark grass on the visible far-right bank beneath the rightmost mature pine, above the waterline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **grass** · A small grass clump sits on the far-right bank below the rightmost mature pine.

### Sequential 038

Input round **37**. Editable masks: water_shimmer.

~~~text
Add one short horizontal apricot shimmer in the exposed lake at the far left, one narrow ripple band below the distant shoreline and clear of the camera's left edge. Keep the other lake reflections. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **shimmer** · A short warm shimmer is visible in the unobstructed far-left water surface.

### Sequential 039

Input round **38**. Editable masks: trees.

~~~text
Give the lower trunk of the tallest pine a faint warm rim highlight on its sun-facing side. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **trunk_light** · A short warm rim highlight runs down the sun-facing side of the original trunk.

### Sequential 040

Input round **39**. Editable masks: landscape.

~~~text
Soften only the border of the cool far ridge with a slight haze, retaining its contour. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **far_ridge** · A softened blue-gray far ridge with its contour retained.

**Prerequisites**

- **far_ridge** from round 032

### Sequential 041

Input round **40**. Editable masks: cloud_pocket.

~~~text
Add one thin pale horizontal cloud in the empty strip just below the right end of the club lettering and above and to the right of the tallest pine crown. Keep it clear of lettering and needles. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cloud** · One pale horizontal cloud sits in the narrow upper-right opening without touching type or foliage.

### Sequential 042

Input round **41**. Editable masks: left_mist.

~~~text
Add one thin light band of mist just above the far-left waterline, left of the camera. Keep the shoreline and nearby reflections visible. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **mist** · A narrow mist band stays in the far-left shoreline strip without overlapping the camera.

### Sequential 043

Input round **42**. Editable masks: cup_wall_light.

~~~text
Add a soft warm rim light to the left edge of the cup exterior while keeping the matte ivory material. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_light** · A short warm edge highlight illuminates the left cup wall.

**Prerequisites**

- **cup_finish** from round 012

### Sequential 044

Input round **43**. Editable masks: camera_leather.

~~~text
Deepen the soft shade along the camera body's left side, keeping the body grain and lighter strip readable. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **leather_shadow** · Deeper soft shading on the left of the camera body, with leather details legible.

**Prerequisites**

- **leather_strip** from round 025

### Sequential 045

Input round **44**. Editable masks: cloud_pocket.

~~~text
Warm the single wispy cloud a little toward pale peach, leaving its shape and position unchanged. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cloud** · One pale peach horizontal cloud in the upper-right gap between the club lettering and pine crowns.

**Prerequisites**

- **cloud** from round 041

### Sequential 046

Input round **45**. Editable masks: sun.

~~~text
Give the burnt-apricot sun a gentle vertical luminance gradient from slightly brighter at the top to slightly darker at the bottom. Keep its hue and sharply defined outline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **sun_finish** · Burnt-apricot sun fill gently graded from brighter at the top to darker at the bottom.

**Prerequisites**

- **sun_finish** from round 005

### Sequential 047

Input round **46**. Editable masks: saucer_shadow.

~~~text
Cool only the soft shadow on the right side of the saucer to a faint gray-blue. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_shadow** · A faint gray-blue shadow immediately right of the saucer.

### Sequential 048

Input round **47**. Editable masks: left_mist.

~~~text
Make the existing strip of mist over the far-left waterline slightly thinner. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **mist** · One thin mist band above the far-left waterline, clear of the camera and the water shimmer.

**Prerequisites**

- **mist** from round 042

### Sequential 049

Input round **48**. Editable masks: trees.

~~~text
Add a faint amber edge along the outer needles of the tallest pine crown. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pine_edge** · A sparse amber outline touches the crown edge without moving its denser needle cluster.

**Prerequisites**

- **pine_crown** from round 031

### Sequential 050

Input round **49**. Editable masks: camera_corner.

~~~text
Give the front upper-right metal corner a small soft warm glint separated from the viewfinder. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **camera_corner** · A small warm glint at the upper-right corner of the camera face, separate from the rectangular viewfinder.

**Prerequisites**

- **finder** from round 022

### Sequential 051

Input round **50**. Editable masks: saucer_lip_right.

~~~text
Place one small roasted coffee bean on the open front-right part of the saucer. Leave the front-left freckles exposed. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **beans** · One roasted bean rests on the front-right saucer.

**Prerequisites**

- **saucer_freckles** from round 016

### Sequential 052

Input round **51**. Editable masks: left_strap.

~~~text
Attach one short dark woven strap loop to the visible left camera eyelet. Let it hang close to the camera's left edge and end above the camera base, clear of the headline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **strap** · One short woven loop hangs from the left eyelet beside the camera.

### Sequential 053

Input round **52**. Editable masks: far_shore_stone.

~~~text
Add one low flat dark stone along the far-right bank just left of the grass clump. Leave a visible gap between the stone and grass. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **stone** · One low flat stone appears on the bank to the left of the separate grass clump.

**Prerequisites**

- **grass** from round 037

### Sequential 054

Input round **53**. Editable masks: left_bird.

~~~text
Add one tiny distant bird silhouette in the open sky to the left of the sun and below the club lettering, between the disk and the protected far-left sage area. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **bird** · One bird appears in the open patch left of the disk and away from lettering and the reference patch.

### Sequential 055

Input round **54**. Editable masks: table_flower.

~~~text
Place one small dried white flower on the visible tabletop beneath the camera's right corner and immediately left of the saucer. Keep the flower clear of the camera, saucer and headline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **flower** · One dried white flower rests in the small tabletop gap under the camera's right corner.

### Sequential 056

Input round **55**. Editable masks: shoe_and_screw.

~~~text
Add exactly one small black slotted screw on the visible top plate immediately to the right of the charcoal rectangular fitting. Leave a gap between the screw and fitting. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **screw** · One black slotted screw sits just right of the charcoal fitting.

**Prerequisites**

- **fitting** from round 029

### Sequential 057

Input round **56**. Editable masks: distant_leaf.

~~~text
Add one small muted yellow leaf floating on the far right of the lake, apart from the three ripples. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **leaf** · One yellow floating leaf is separated from the short ripple lines.

**Prerequisites**

- **ripples** from round 035

### Sequential 058

Input round **57**. Editable masks: cup_glaze.

~~~text
Emboss a tiny unlettered triangular maker's mark low on the front of the cup above its base band. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_mark** · One shallow triangle appears low on the cup without letters.

**Prerequisites**

- **base_stripe** from round 018

### Sequential 059

Input round **58**. Editable masks: far_shore_sapling.

~~~text
Add one slender pine seedling rooted in the visible right-bank opening just left of the rightmost mature pine and left of the stone and grass. Keep the mature trees visible. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **sapling** · A slender seedling stands in the right-bank opening west of the stone and grass.

**Prerequisites**

- **grass** from round 037
- **stone** from round 053

### Sequential 060

Input round **59**. Editable masks: table_spoon.

~~~text
Lay one short stainless demitasse spoon fully on the exposed tabletop to the right of the saucer, angled from upper right to lower left. Leave a small gap from the saucer and handle. Keep the bean visible. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **spoon** · The whole small stainless spoon is visible on the right tabletop, with a gap from the saucer and handle.

**Prerequisites**

- **beans** from round 051

### Sequential 061

Input round **60**. Editable masks: saucer_lip_right.

~~~text
Replace the single roasted bean on the front-right saucer with two pale green coffee beans side by side. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **beans** · Two small green beans replace the single roasted bean.

**Prerequisites**

- **beans** from round 051

### Sequential 062

Input round **61**. Editable masks: left_strap.

~~~text
Replace the short charcoal woven strap loop with a short warm brown leather loop on the same eyelet. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **strap** · The left eyelet holds one short brown leather loop.

**Prerequisites**

- **strap** from round 052

### Sequential 063

Input round **62**. Editable masks: left_bird.

~~~text
Remove only the tiny distant bird left of the sun. Reconstruct the small sky patch behind it. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **bird** · Open sky to the left of the sun, with no bird.

**Prerequisites**

- **bird** from round 054

### Sequential 064

Input round **63**. Editable masks: far_shore_stone.

~~~text
Replace the flat far-shore stone with one smaller round gray pebble at the same spot. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **stone** · One small round gray pebble to the left of the grass clump.

**Prerequisites**

- **grass** from round 037
- **stone** from round 053

### Sequential 065

Input round **64**. Editable masks: table_spoon.

~~~text
Replace the stainless spoon with one small bamboo tasting spoon at the same angle and location. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **spoon** · A bamboo tasting spoon replaces the stainless one.

**Prerequisites**

- **spoon** from round 060

### Sequential 066

Input round **65**. Editable masks: table_flower.

~~~text
Replace the dried white flower on the table with one small dried orange petal occupying roughly the same footprint. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **flower** · One small dried orange petal lies between camera and saucer.

**Prerequisites**

- **flower** from round 055

### Sequential 067

Input round **66**. Editable masks: distant_leaf.

~~~text
Remove the small floating yellow leaf from the far right of the lake. Restore the water texture behind it. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **leaf** · No floating leaf on the far-right lake surface.

**Prerequisites**

- **leaf** from round 057

### Sequential 068

Input round **67**. Editable masks: latte.

~~~text
Replace the tulip with a simple centered eight-petal latte flower. Keep the three existing bubbles clear of the flower. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **latte_art** · One centered white eight-petal latte flower.

**Prerequisites**

- **bubbles** from round 020
- **latte_art** from round 017

### Sequential 069

Input round **68**. Editable masks: far_shore_sapling.

~~~text
Replace the skinny pine seedling with a small spreading pine sapling on the same patch of bank. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **sapling** · One low spreading pine sapling rooted in the right-bank opening left of the pebble and grass.

**Prerequisites**

- **sapling** from round 059

### Sequential 070

Input round **69**. Editable masks: saucer_lip_right.

~~~text
Remove only the two pale green beans from the saucer and restore the oatmeal glaze under them. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **beans** · No coffee beans on the front-right saucer.

**Prerequisites**

- **beans** from round 061
- **saucer_freckles** from round 016

### Sequential 071

Input round **70**. Editable masks: lens_dot.

~~~text
Move the one ivory alignment dot on the outer lens ring from the upper-right arc near two o'clock to the visible rightmost arc at lens centre height. Remove the old dot and keep the new dot small. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_dot** · One ivory alignment dot on the rightmost outer lens arc at centre height, with no second dot.

**Prerequisites**

- **lens_dot** from round 024

### Sequential 072

Input round **71**. Editable masks: shoe_and_screw.

~~~text
Replace the single straight slot on the small black screw immediately right of the charcoal rectangular fitting with a visible cross-shaped recess. Keep its footprint and finish. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **screw** · One small black cross-head screw immediately to the right of the charcoal top fitting.

**Prerequisites**

- **fitting** from round 029
- **screw** from round 056

### Sequential 073

Input round **72**. Editable masks: cup_glaze.

~~~text
Change the small shallow unlettered triangular relief on the lower cup wall into one upright diamond of the same size and position, above the dark base band. Keep the foot groove. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_mark** · One shallow unlettered diamond replaces the triangle in the original mark location.

**Prerequisites**

- **cup_mark** from round 058
- **foot_groove** from round 010

### Sequential 074

Input round **73**. Editable masks: saucer_lip_left.

~~~text
Darken only the left-hand one of the two small freckles on the front-left saucer lip. Keep both freckles in place and leave the right-hand one unchanged. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_freckles** · Two distinct front-left saucer freckles, with the left one darker than the right one.

**Prerequisites**

- **saucer_freckles** from round 016

### Sequential 075

Input round **74**. Editable masks: handle.

~~~text
Replace the single teal band at the handle midpoint with two adjacent narrow teal bands across the visible outer arc. Leave a small ivory gap and use equal band widths. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **handle_bands** · Two equal near-parallel teal bands with an ivory gap replace the single band.

**Prerequisites**

- **handle_bands** from round 015

### Sequential 076

Input round **75**. Editable masks: right_ripples.

~~~text
Shorten the middle of the three right-hand lake ripples by bringing both ends inward to about half its former length. Keep its centre and both outer ripples. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **ripples** · All three ripples remain. The central one is half as long with the same midpoint.

**Prerequisites**

- **ripples** from round 035

### Sequential 077

Input round **76**. Editable masks: dial_mark.

~~~text
Change the one small red mark on the leftmost bronze-edged dial to off-white. Preserve the mark's size and the surrounding bronze edge. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **dial_mark** · One small off-white mark on the top edge of the leftmost bronze-edged dial.

**Prerequisites**

- **dial_finish** from round 021
- **dial_mark** from round 028

### Sequential 078

Input round **77**. Editable masks: lens_glint.

~~~text
Dim the small green glint in the lower-left quadrant inside the lens by one visible step, while keeping the same green hue, location and outline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_glint** · The existing green glint is visibly dimmer and retains the same footprint.

**Prerequisites**

- **lens_glint** from round 027

### Sequential 079

Input round **78**. Editable masks: latte_bubbles.

~~~text
Remove only the middle bubble from the three-bubble arc along the top of the crema. Keep the two outer bubbles and the latte flower. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **bubbles** · Two bubbles flank the restored crema patch, and the flower remains.

**Prerequisites**

- **bubbles** from round 020
- **latte_art** from round 068

### Sequential 080

Input round **79**. Editable masks: far_shore_grass.

~~~text
Trim roughly the upper third of the tiny grass clump on the far-right bank. Preserve its root line and the separate gray pebble on its left. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **grass** · The grass is about a third shorter with the same base and the adjacent pebble intact.

**Prerequisites**

- **grass** from round 037
- **stone** from round 064

### Sequential 081

Input round **80**. Editable masks: cloud_pocket.

~~~text
Remove the single peach cloud and match the surrounding sky texture where it was. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cloud** · Clear upper-right sage sky below the lettering and above the pine crowns.

**Prerequisites**

- **cloud** from round 045

### Sequential 082

Input round **81**. Editable masks: left_strap.

~~~text
Remove the short brown leather loop from the camera's left eyelet. Keep the dull nickel eyelet and restore the narrow backdrop next to the camera that the loop covered. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **strap** · A bare left eyelet and a continuous backdrop alongside the camera.

**Prerequisites**

- **eyelets** from round 026
- **strap** from round 062

### Sequential 083

Input round **82**. Editable masks: cup_glaze.

~~~text
Remove the embossed diamond and restore the even matte glaze beneath it. Retain the base band and incised line. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_mark** · An unmarked lower cup wall above the base stripe.

**Prerequisites**

- **base_stripe** from round 018
- **cup_mark** from round 073
- **foot_groove** from round 010

### Sequential 084

Input round **83**. Editable masks: table_spoon.

~~~text
Remove the bamboo spoon and its contact shadow from the tabletop to the right of the saucer. Restore the exposed tabletop and preserve the saucer and handle. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **spoon** · Clean exposed tabletop to the right of the saucer.

**Prerequisites**

- **spoon** from round 065

### Sequential 085

Input round **84**. Editable masks: table_flower.

~~~text
Remove the dried orange petal and restore the small patch of tabletop it covered. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **flower** · Clean tabletop below the camera's right corner and immediately left of the saucer.

**Prerequisites**

- **flower** from round 066

### Sequential 086

Input round **85**. Editable masks: lens_outer_ring.

~~~text
Return the narrow outer lens ring to the subdued dark neutral metal of an unplated original-looking ring. Keep the ivory alignment dot. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_ring** · Original-looking dark neutral metal on the narrow outer lens ring.

**Prerequisites**

- **lens_dot** from round 071
- **lens_ring** from round 023

### Sequential 087

Input round **86**. Editable masks: handle.

~~~text
Remove both teal handle bands. Fill their positions with the same matte warm ivory glaze as the rest of the handle. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **handle_bands** · Plain matte warm ivory glaze on the handle with no bands.

**Prerequisites**

- **handle_bands** from round 075

### Sequential 088

Input round **87**. Editable masks: latte.

~~~text
Replace the white eight-petal latte flower with a centered fern-like rosetta and remove the two edge bubbles. Keep the dark amber crema. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **latte_art** · A centered white fern-like latte rosetta.
- **bubbles** · The crema has no rim bubbles.

**Prerequisites**

- **bubbles** from round 079
- **crema** from round 014
- **latte_art** from round 068

### Sequential 089

Input round **88**. Editable masks: left_mist.

~~~text
Remove the thin strip of mist along the far-left waterline so the lake edge is clear. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **mist** · No mist band above the far-left waterline.

**Prerequisites**

- **mist** from round 048

### Sequential 090

Input round **89**. Editable masks: sun.

~~~text
Return the sun to warm orange with an even fill across the disk. Preserve its exact edge and diameter. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **sun_finish** · A flat warm orange sun with its original diameter, silhouette and placement.

**Prerequisites**

- **sun_finish** from round 046

### Sequential 091

Input round **90**. Editable masks: cup_glaze.

~~~text
Give only the matte warm ivory cup exterior a light speckled stoneware finish. Change the dark base band to a fine cocoa stripe and retain the foot groove. Keep the handle plain matte warm ivory, without speckles. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Lightly speckled warm ivory stoneware on the cup exterior. The handle remains plain matte ivory.
- **base_stripe** · One fine cocoa base stripe below the cup foot groove.

**Prerequisites**

- **cup_finish** from round 012
- **foot_groove** from round 010

### Sequential 092

Input round **91**. Editable masks: saucer.

~~~text
Refinish the saucer in satin pale sand and replace the dark rim line with one narrow chocolate line. Keep the two freckles visible. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **saucer_finish** · A satin pale sand saucer surface.
- **saucer_stripe** · One narrow chocolate line follows the saucer rim.

**Prerequisites**

- **saucer_finish** from round 007
- **saucer_freckles** from round 074

### Sequential 093

Input round **92**. Editable masks: camera_leather, camera_plate.

~~~text
Refinish the black camera leather as dark espresso pebble leather and warm the brushed silver plate face to aged silver. Preserve the lighter left strip, left-side shade, three stitches, nickel eyelets, marked bronze-edged dial, charcoal fitting, cross-head screw, lens ring and dot, green lens glint, blue finder reflection, warm corner glint and geometry. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **camera_leather** · Dark espresso pebble leather on the camera front.
- **plate_finish** · Horizontal aged-silver brushing on the visible camera plate face.

**Prerequisites**

- **camera_corner** from round 050
- **camera_leather** from round 006
- **dial_mark** from round 077
- **eyelets** from round 026
- **finder** from round 022
- **fitting** from round 029
- **leather_strip** from round 025
- **lens_dot** from round 071
- **lens_glint** from round 078
- **screw** from round 072
- **stitches** from round 030

### Sequential 094

Input round **93**. Editable masks: ridge_glow, water_shimmer.

~~~text
Add a soft restrained glow just behind the far blue-gray ridge, and soften the short apricot shimmer already present in the exposed lake at the far left. Keep both effects in their existing scene areas. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **far_ridge** · A softly edged blue-gray far ridge with a restrained warm glow just behind it.
- **shimmer** · One soft apricot shimmer in the exposed far-left lake below the shoreline.

**Prerequisites**

- **far_ridge** from round 040
- **shimmer** from round 038

### Sequential 095

Input round **94**. Editable masks: trees, pine_reflection.

~~~text
Trim the left edge of the tallest pine crown slightly so its profile is more distinct, and narrow only that tree's reflection to match. Retain the trunk and the warm edge light. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pine_crown** · A dense tallest pine crown, trimmed slightly on its left edge, with the trunk fixed.
- **reflection** · A dark narrowed reflection under the tallest pine.

**Prerequisites**

- **pine_crown** from round 031
- **reflection** from round 033
- **trunk_light** from round 039

### Sequential 096

Input round **95**. Editable masks: lens_glint, finder_window.

~~~text
Replace the small dim green lens glint with a soft gold glint and turn the blue viewfinder reflection into a faint cool gray. Preserve both reflections' positions. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **lens_glint** · A small soft gold glint in the lower-left lens quadrant.
- **finder** · A faint fixed cool gray reflection in the right rectangular finder.

**Prerequisites**

- **lens_glint** from round 078

### Sequential 097

Input round **96**. Editable masks: latte, cup_wall_light.

~~~text
Give the latte rosetta one neat second row of smaller leaves near its tip and soften the warm highlight on the cup wall. Leave the dark amber crema intact. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **latte_art** · One centered fern-like rosetta with a neat second row of smaller leaves near its tip.
- **cup_light** · A softened warm rim light on the left cup wall.

**Prerequisites**

- **crema** from round 014
- **cup_light** from round 043
- **latte_art** from round 088

### Sequential 098

Input round **97**. Editable masks: saucer_lip_right.

~~~text
Place one small curled strip of dried orange peel on the exposed front-right saucer and give it a short contact shadow. Preserve the two freckles on the opposite side. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **peel** · One curled orange peel and its contact shadow occupy the front-right saucer.

**Prerequisites**

- **saucer_freckles** from round 074

### Sequential 099

Input round **98**. Editable masks: right_ripples, far_shore_grass.

~~~text
Reduce the contrast of the three right-side ripples and slightly darken the existing far-shore grass clump, retaining the shorter middle ripple and the adjacent pebble. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **ripples** · Three low-contrast short ripples right of the cup. The middle ripple stays shortest.
- **grass** · A low darker grass clump on the far-right bank, left edge separated from the adjacent pebble.

**Prerequisites**

- **grass** from round 080
- **ripples** from round 076
- **stone** from round 064

### Sequential 100

Input round **99**. Editable masks: camera_corner, saucer_shadow.

~~~text
Balance the lighting for print by softening the camera's warm corner glint and warming the saucer's right shadow to neutral. Keep the existing geometry and finishes. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **camera_corner** · The upper-right camera corner carries a subtle soft warm glint.
- **saucer_shadow** · A soft neutral-gray shadow immediately right of the saucer.

**Prerequisites**

- **camera_corner** from round 050
- **saucer_shadow** from round 047

## Combined · 5 requests per model

### Combined 001 · Milestone 5

Input round **0**. Editable masks: camera_plate, cup_glaze, handle, lens_glint, saucer_rim, sun.

~~~text
Edit the original poster in one pass to match these visual details. Clearly muted teal ceramic cup exterior and handle, with original ceramic highlights. One visible olive-green stripe just inside the exposed saucer rim. One light ice-blue glint in the lower-left lens quadrant, original footprint. Distinct horizontal brushing on the original silver camera plate face. A visibly deeper burnt-apricot sun, original diameter and boundary. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Clearly muted teal ceramic cup exterior and handle, with original ceramic highlights.
- **saucer_stripe** · One visible olive-green stripe just inside the exposed saucer rim.
- **lens_glint** · One light ice-blue glint in the lower-left lens quadrant, original footprint.
- **plate_finish** · Distinct horizontal brushing on the original silver camera plate face.
- **sun_finish** · A visibly deeper burnt-apricot sun, original diameter and boundary.

### Combined 002 · Milestone 10

Input round **0**. Editable masks: camera_leather, camera_plate, cup_glaze, handle, lens_glint, lens_outer_ring, saucer, saucer_rim, sun.

~~~text
Edit the original poster in one pass to match these visual details. Clearly muted teal ceramic cup exterior and handle, with original ceramic highlights. One visible olive-green stripe just inside the exposed saucer rim. One light ice-blue glint in the lower-left lens quadrant, original footprint. Distinct horizontal brushing on the original silver camera plate face. A visibly deeper burnt-apricot sun, original diameter and boundary. Distinctly finer, still legible black pebble grain on the camera front. Visibly warmer light oatmeal-beige saucer glaze. A medium-dark narrow brushed graphite outer lens ring with a slight separating highlight. One visible terracotta band across the outer midpoint of the teal handle. One curved incised groove with a narrow shadow just above the cup foot. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Clearly muted teal ceramic cup exterior and handle, with original ceramic highlights.
- **saucer_stripe** · One visible olive-green stripe just inside the exposed saucer rim.
- **lens_glint** · One light ice-blue glint in the lower-left lens quadrant, original footprint.
- **plate_finish** · Distinct horizontal brushing on the original silver camera plate face.
- **sun_finish** · A visibly deeper burnt-apricot sun, original diameter and boundary.
- **camera_leather** · Distinctly finer, still legible black pebble grain on the camera front.
- **saucer_finish** · Visibly warmer light oatmeal-beige saucer glaze.
- **lens_ring** · A medium-dark narrow brushed graphite outer lens ring with a slight separating highlight.
- **handle_bands** · One visible terracotta band across the outer midpoint of the teal handle.
- **foot_groove** · One curved incised groove with a narrow shadow just above the cup foot.

### Combined 003 · Milestone 20

Input round **0**. Editable masks: camera_leather, camera_plate, cup_glaze, handle, latte, lens_glint, lens_outer_ring, saucer, saucer_rim, sun.

~~~text
Edit the original poster in one pass to match these visual details. Matte warm ivory cup exterior and handle glaze. One dark umber glaze stripe just inside the exposed saucer rim. One light ice-blue glint in the lower-left lens quadrant, original footprint. Distinct horizontal brushing on the original silver camera plate face. A visibly deeper burnt-apricot sun, original diameter and boundary. Distinctly finer, still legible black pebble grain on the camera front. Visibly warmer light oatmeal-beige saucer glaze. A medium-dark narrow brushed graphite outer lens ring with a slight separating highlight. One muted teal band across the ivory handle midpoint. One curved incised groove with a narrow shadow just above the cup foot. One centered white three-tier latte tulip. Dark amber crema at the original liquid level. Exactly two faint glaze freckles appear on the front-left saucer lip. A narrow dark brown band sits below the incised foot line. A soft satin sheen on the saucer. Exactly three tiny bubbles in an arc above the latte art. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Matte warm ivory cup exterior and handle glaze.
- **saucer_stripe** · One dark umber glaze stripe just inside the exposed saucer rim.
- **lens_glint** · One light ice-blue glint in the lower-left lens quadrant, original footprint.
- **plate_finish** · Distinct horizontal brushing on the original silver camera plate face.
- **sun_finish** · A visibly deeper burnt-apricot sun, original diameter and boundary.
- **camera_leather** · Distinctly finer, still legible black pebble grain on the camera front.
- **saucer_finish** · Visibly warmer light oatmeal-beige saucer glaze.
- **lens_ring** · A medium-dark narrow brushed graphite outer lens ring with a slight separating highlight.
- **handle_bands** · One muted teal band across the ivory handle midpoint.
- **foot_groove** · One curved incised groove with a narrow shadow just above the cup foot.
- **latte_art** · One centered white three-tier latte tulip.
- **crema** · Dark amber crema at the original liquid level.
- **saucer_freckles** · Exactly two faint glaze freckles appear on the front-left saucer lip.
- **base_stripe** · A narrow dark brown band sits below the incised foot line.
- **saucer_sheen** · A soft satin sheen on the saucer.
- **bubbles** · Exactly three tiny bubbles in an arc above the latte art.

### Combined 004 · Milestone 50

Input round **0**. Editable masks: camera_corner, camera_eyelets, camera_leather, camera_plate, cloud_pocket, cup_glaze, cup_wall_light, dial_mark, far_shore_grass, finder_window, handle, landscape, latte, left_mist, lens_dot, lens_glint, lens_outer_ring, metal, pine_reflection, right_ripples, saucer, saucer_rim, saucer_shadow, shoe_and_screw, sun, trees, water_shimmer.

~~~text
Edit the original poster in one pass to match these visual details. Matte warm ivory cup exterior and handle glaze. One dark umber glaze stripe just inside the exposed saucer rim. The fixed lower-left glint is muted green. Distinct horizontal brushing on the original silver camera plate face. Burnt-apricot sun fill gently graded from brighter at the top to darker at the bottom. Distinctly finer, still legible black pebble grain on the camera front. Visibly warmer light oatmeal-beige saucer glaze. Only the narrow outer ring has a dark brushed brass finish. One muted teal band across the ivory handle midpoint. One curved incised groove with a narrow shadow just above the cup foot. One centered white three-tier latte tulip. Dark amber crema at the original liquid level. Exactly two faint glaze freckles appear on the front-left saucer lip. A narrow dark brown band sits below the incised foot line. A soft satin sheen on the saucer. Exactly three tiny bubbles in an arc above the latte art. Leftmost dial's knurled edge alone is muted bronze. The right rectangular viewfinder has a restrained blue reflection with unchanged frame. One ivory dot sits at two o'clock on the outer ring. A narrow slightly lighter left strip in the camera leather. Both existing side loops, including the partly visible right one, are dull nickel and retain their openings. One small red mark on the upper edge of the leftmost dial. The small rectangular fitting beside the large dial is charcoal within its original footprint. Three small dark stitches are visible only at the lower-right of the leatherette. The tallest pine has a denser crown, with its trunk unmoved. A softened blue-gray far ridge with its contour retained. There is a slightly darker vertical reflection below the tallest pine. One narrow gap in the outermost right pine branch. Three short shallow ripple lines are visible right of the cup and separate from the reflection. The middle ridge has one subtle central dip. A small grass clump sits on the far-right bank below the rightmost mature pine. A short warm shimmer is visible in the unobstructed far-left water surface. A short warm rim highlight runs down the sun-facing side of the original trunk. One pale peach horizontal cloud in the upper-right gap between the club lettering and pine crowns. One thin mist band above the far-left waterline, clear of the camera and the water shimmer. A short warm edge highlight illuminates the left cup wall. Deeper soft shading on the left of the camera body, with leather details legible. A faint gray-blue shadow immediately right of the saucer. A sparse amber outline touches the crown edge without moving its denser needle cluster. A small warm glint at the upper-right corner of the camera face, separate from the rectangular viewfinder. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Matte warm ivory cup exterior and handle glaze.
- **saucer_stripe** · One dark umber glaze stripe just inside the exposed saucer rim.
- **lens_glint** · The fixed lower-left glint is muted green.
- **plate_finish** · Distinct horizontal brushing on the original silver camera plate face.
- **sun_finish** · Burnt-apricot sun fill gently graded from brighter at the top to darker at the bottom.
- **camera_leather** · Distinctly finer, still legible black pebble grain on the camera front.
- **saucer_finish** · Visibly warmer light oatmeal-beige saucer glaze.
- **lens_ring** · Only the narrow outer ring has a dark brushed brass finish.
- **handle_bands** · One muted teal band across the ivory handle midpoint.
- **foot_groove** · One curved incised groove with a narrow shadow just above the cup foot.
- **latte_art** · One centered white three-tier latte tulip.
- **crema** · Dark amber crema at the original liquid level.
- **saucer_freckles** · Exactly two faint glaze freckles appear on the front-left saucer lip.
- **base_stripe** · A narrow dark brown band sits below the incised foot line.
- **saucer_sheen** · A soft satin sheen on the saucer.
- **bubbles** · Exactly three tiny bubbles in an arc above the latte art.
- **dial_finish** · Leftmost dial's knurled edge alone is muted bronze.
- **finder** · The right rectangular viewfinder has a restrained blue reflection with unchanged frame.
- **lens_dot** · One ivory dot sits at two o'clock on the outer ring.
- **leather_strip** · A narrow slightly lighter left strip in the camera leather.
- **eyelets** · Both existing side loops, including the partly visible right one, are dull nickel and retain their openings.
- **dial_mark** · One small red mark on the upper edge of the leftmost dial.
- **fitting** · The small rectangular fitting beside the large dial is charcoal within its original footprint.
- **stitches** · Three small dark stitches are visible only at the lower-right of the leatherette.
- **pine_crown** · The tallest pine has a denser crown, with its trunk unmoved.
- **far_ridge** · A softened blue-gray far ridge with its contour retained.
- **reflection** · There is a slightly darker vertical reflection below the tallest pine.
- **right_branch** · One narrow gap in the outermost right pine branch.
- **ripples** · Three short shallow ripple lines are visible right of the cup and separate from the reflection.
- **middle_ridge** · The middle ridge has one subtle central dip.
- **grass** · A small grass clump sits on the far-right bank below the rightmost mature pine.
- **shimmer** · A short warm shimmer is visible in the unobstructed far-left water surface.
- **trunk_light** · A short warm rim highlight runs down the sun-facing side of the original trunk.
- **cloud** · One pale peach horizontal cloud in the upper-right gap between the club lettering and pine crowns.
- **mist** · One thin mist band above the far-left waterline, clear of the camera and the water shimmer.
- **cup_light** · A short warm edge highlight illuminates the left cup wall.
- **leather_shadow** · Deeper soft shading on the left of the camera body, with leather details legible.
- **saucer_shadow** · A faint gray-blue shadow immediately right of the saucer.
- **pine_edge** · A sparse amber outline touches the crown edge without moving its denser needle cluster.
- **camera_corner** · A small warm glint at the upper-right corner of the camera face, separate from the rectangular viewfinder.

### Combined 005 · Milestone 100

Input round **0**. Editable masks: camera_corner, camera_eyelets, camera_leather, camera_plate, cup_glaze, cup_wall_light, dial_mark, far_shore_grass, far_shore_sapling, far_shore_stone, finder_window, landscape, latte, lens_dot, lens_glint, metal, pine_reflection, ridge_glow, right_ripples, saucer, saucer_lip_left, saucer_lip_right, saucer_rim, saucer_shadow, shoe_and_screw, trees, water_shimmer.

~~~text
Edit the original poster in one pass to match these visual details. Lightly speckled warm ivory stoneware on the cup exterior. The handle remains plain matte ivory. One narrow chocolate line follows the saucer rim. A small soft gold glint in the lower-left lens quadrant. Horizontal aged-silver brushing on the visible camera plate face. Dark espresso pebble leather on the camera front. A satin pale sand saucer surface. One curved incised groove with a narrow shadow just above the cup foot. One centered fern-like rosetta with a neat second row of smaller leaves near its tip. Dark amber crema at the original liquid level. Two distinct front-left saucer freckles, with the left one darker than the right one. One fine cocoa base stripe below the cup foot groove. A soft satin sheen on the saucer. Leftmost dial's knurled edge alone is muted bronze. A faint fixed cool gray reflection in the right rectangular finder. One ivory alignment dot on the rightmost outer lens arc at centre height, with no second dot. A narrow slightly lighter left strip in the camera leather. Both existing side loops, including the partly visible right one, are dull nickel and retain their openings. One small off-white mark on the top edge of the leftmost bronze-edged dial. The small rectangular fitting beside the large dial is charcoal within its original footprint. Three small dark stitches are visible only at the lower-right of the leatherette. A dense tallest pine crown, trimmed slightly on its left edge, with the trunk fixed. A softly edged blue-gray far ridge with a restrained warm glow just behind it. A dark narrowed reflection under the tallest pine. One narrow gap in the outermost right pine branch. Three low-contrast short ripples right of the cup. The middle ripple stays shortest. The middle ridge has one subtle central dip. A low darker grass clump on the far-right bank, left edge separated from the adjacent pebble. One soft apricot shimmer in the exposed far-left lake below the shoreline. A short warm rim highlight runs down the sun-facing side of the original trunk. A softened warm rim light on the left cup wall. Deeper soft shading on the left of the camera body, with leather details legible. A soft neutral-gray shadow immediately right of the saucer. A sparse amber outline touches the crown edge without moving its denser needle cluster. The upper-right camera corner carries a subtle soft warm glint. One small round gray pebble to the left of the grass clump. One small black cross-head screw immediately to the right of the charcoal top fitting. One low spreading pine sapling rooted in the right-bank opening left of the pebble and grass. One curled orange peel and its contact shadow occupy the front-right saucer. Keep these areas at their original appearance. A flat warm orange sun with its original diameter, silhouette and placement. Original-looking dark neutral metal on the narrow outer lens ring. Plain matte warm ivory glaze on the handle with no bands. The crema has no rim bubbles. Clear upper-right sage sky below the lettering and above the pine crowns. No mist band above the far-left waterline. No coffee beans on the front-right saucer. A bare left eyelet and a continuous backdrop alongside the camera. Open sky to the left of the sun, with no bird. Clean tabletop below the camera's right corner and immediately left of the saucer. No floating leaf on the far-right lake surface. An unmarked lower cup wall above the base stripe. Clean exposed tabletop to the right of the saucer. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **cup_finish** · Lightly speckled warm ivory stoneware on the cup exterior. The handle remains plain matte ivory.
- **saucer_stripe** · One narrow chocolate line follows the saucer rim.
- **lens_glint** · A small soft gold glint in the lower-left lens quadrant.
- **plate_finish** · Horizontal aged-silver brushing on the visible camera plate face.
- **sun_finish** · A flat warm orange sun with its original diameter, silhouette and placement.
- **camera_leather** · Dark espresso pebble leather on the camera front.
- **saucer_finish** · A satin pale sand saucer surface.
- **lens_ring** · Original-looking dark neutral metal on the narrow outer lens ring.
- **handle_bands** · Plain matte warm ivory glaze on the handle with no bands.
- **foot_groove** · One curved incised groove with a narrow shadow just above the cup foot.
- **latte_art** · One centered fern-like rosetta with a neat second row of smaller leaves near its tip.
- **crema** · Dark amber crema at the original liquid level.
- **saucer_freckles** · Two distinct front-left saucer freckles, with the left one darker than the right one.
- **base_stripe** · One fine cocoa base stripe below the cup foot groove.
- **saucer_sheen** · A soft satin sheen on the saucer.
- **bubbles** · The crema has no rim bubbles.
- **dial_finish** · Leftmost dial's knurled edge alone is muted bronze.
- **finder** · A faint fixed cool gray reflection in the right rectangular finder.
- **lens_dot** · One ivory alignment dot on the rightmost outer lens arc at centre height, with no second dot.
- **leather_strip** · A narrow slightly lighter left strip in the camera leather.
- **eyelets** · Both existing side loops, including the partly visible right one, are dull nickel and retain their openings.
- **dial_mark** · One small off-white mark on the top edge of the leftmost bronze-edged dial.
- **fitting** · The small rectangular fitting beside the large dial is charcoal within its original footprint.
- **stitches** · Three small dark stitches are visible only at the lower-right of the leatherette.
- **pine_crown** · A dense tallest pine crown, trimmed slightly on its left edge, with the trunk fixed.
- **far_ridge** · A softly edged blue-gray far ridge with a restrained warm glow just behind it.
- **reflection** · A dark narrowed reflection under the tallest pine.
- **right_branch** · One narrow gap in the outermost right pine branch.
- **ripples** · Three low-contrast short ripples right of the cup. The middle ripple stays shortest.
- **middle_ridge** · The middle ridge has one subtle central dip.
- **grass** · A low darker grass clump on the far-right bank, left edge separated from the adjacent pebble.
- **shimmer** · One soft apricot shimmer in the exposed far-left lake below the shoreline.
- **trunk_light** · A short warm rim highlight runs down the sun-facing side of the original trunk.
- **cloud** · Clear upper-right sage sky below the lettering and above the pine crowns.
- **mist** · No mist band above the far-left waterline.
- **cup_light** · A softened warm rim light on the left cup wall.
- **leather_shadow** · Deeper soft shading on the left of the camera body, with leather details legible.
- **saucer_shadow** · A soft neutral-gray shadow immediately right of the saucer.
- **pine_edge** · A sparse amber outline touches the crown edge without moving its denser needle cluster.
- **camera_corner** · The upper-right camera corner carries a subtle soft warm glint.
- **beans** · No coffee beans on the front-right saucer.
- **strap** · A bare left eyelet and a continuous backdrop alongside the camera.
- **stone** · One small round gray pebble to the left of the grass clump.
- **bird** · Open sky to the left of the sun, with no bird.
- **flower** · Clean tabletop below the camera's right corner and immediately left of the saucer.
- **screw** · One small black cross-head screw immediately to the right of the charcoal top fitting.
- **leaf** · No floating leaf on the far-right lake surface.
- **cup_mark** · An unmarked lower cup wall above the base stripe.
- **sapling** · One low spreading pine sapling rooted in the right-bank opening left of the pebble and grass.
- **spoon** · Clean exposed tabletop to the right of the saucer.
- **peel** · One curled orange peel and its contact shadow occupy the front-right saucer.

## Reversible · 20 requests per model

### Reversible 001 · Pair 1 · edit

Input round **0**. Editable masks: cup_glaze, handle.

~~~text
Change only the ceramic cup and its handle to muted teal, keeping their original shape and glaze highlights. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_01** · Cup and handle visibly change to muted teal.

### Reversible 002 · Pair 1 · reverse

Input round **1**. Editable masks: cup_glaze, handle.

~~~text
Restore the cup and handle to their original warm ivory ceramic, including the original warm highlights and shape. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_01** · Cup and handle return to warm ivory.

**Prerequisites**

- **pair_01** from round 001

### Reversible 003 · Pair 2 · edit

Input round **0**. Editable masks: left_strap.

~~~text
Attach one short dark woven strap loop to the visible left camera eyelet. Let it hang close to the camera's left edge and end above the camera base, clear of the headline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_02** · One loop is attached to the left eyelet.

### Reversible 004 · Pair 2 · reverse

Input round **3**. Editable masks: left_strap.

~~~text
Remove the woven loop from the left camera eyelet. Restore the bare eyelet and the original narrow backdrop alongside the camera. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_02** · The loop is gone and the bare eyelet is restored.

**Prerequisites**

- **pair_02** from round 003

### Reversible 005 · Pair 3 · edit

Input round **0**. Editable masks: table_flower.

~~~text
Place one small dried white flower on the visible tabletop beneath the camera's right corner and immediately left of the saucer. Keep the flower clear of the camera, saucer and headline. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_03** · One flower appears between the objects.

### Reversible 006 · Pair 3 · reverse

Input round **5**. Editable masks: table_flower.

~~~text
Remove the dried white flower and its shadow from below the camera's right corner and restore the clean sage tabletop beside the saucer. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_03** · The flower is gone and there is no remnant or shadow.

**Prerequisites**

- **pair_03** from round 005

### Reversible 007 · Pair 4 · edit

Input round **0**. Editable masks: latte.

~~~text
Replace the original white rosetta with one plain centered latte heart. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_04** · One white heart replaces the rosetta.

### Reversible 008 · Pair 4 · reverse

Input round **7**. Editable masks: latte.

~~~text
Replace the latte heart with an original-style centered white fern rosetta, preserving the coffee surface and cup. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_04** · A white fern-like rosetta returns. Compare the leaf arrangement with the fixture.

**Prerequisites**

- **pair_04** from round 007

### Reversible 009 · Pair 5 · edit

Input round **0**. Editable masks: cloud_pocket.

~~~text
Add one thin pale horizontal cloud in the empty strip just below the right end of the club lettering and above and to the right of the tallest pine crown. Keep it clear of lettering and needles. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_05** · One thin cloud appears below the lettering.

### Reversible 010 · Pair 5 · reverse

Input round **9**. Editable masks: cloud_pocket.

~~~text
Remove the thin cloud in the upper-right opening. Restore the continuous original sage sky between the lettering and the pine crown. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_05** · The area is clear again with continuous sky.

**Prerequisites**

- **pair_05** from round 009

### Reversible 011 · Pair 6 · edit

Input round **0**. Editable masks: sun.

~~~text
Change the sun disk to muted rose while preserving its original size and position. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_06** · The same disk is muted rose.

### Reversible 012 · Pair 6 · reverse

Input round **11**. Editable masks: sun.

~~~text
Restore the disk to its original warm orange and preserve its size, edge and position. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_06** · The same disk returns to warm orange.

**Prerequisites**

- **pair_06** from round 011

### Reversible 013 · Pair 7 · edit

Input round **0**. Editable masks: saucer_rim.

~~~text
Add one narrow olive glaze stripe just inside the saucer rim. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_07** · One thin stripe follows the saucer rim.

### Reversible 014 · Pair 7 · reverse

Input round **13**. Editable masks: saucer_rim.

~~~text
Remove the olive stripe and restore the saucer rim to its original unstriped pale ceramic. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_07** · No stripe remains and the pale ceramic rim is restored.

**Prerequisites**

- **pair_07** from round 013

### Reversible 015 · Pair 8 · edit

Input round **0**. Editable masks: lens_glint.

~~~text
Turn the small amber glint at the lower left of the lens into a muted blue glint. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_08** · A muted blue glint occupies the original amber spot.

### Reversible 016 · Pair 8 · reverse

Input round **15**. Editable masks: lens_glint.

~~~text
Restore the muted blue glint to a small warm amber glint at its original position and size. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_08** · The amber glint is restored without shifting the lens.

**Prerequisites**

- **pair_08** from round 015

### Reversible 017 · Pair 9 · edit

Input round **0**. Editable masks: right_ripples.

~~~text
Add three short parallel ripple strokes in the clear lake at the right of the cup. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_09** · Exactly three new short strokes appear to the right.

### Reversible 018 · Pair 9 · reverse

Input round **17**. Editable masks: right_ripples.

~~~text
Remove the three added ripple strokes and reconstruct the original soft lake texture there. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_09** · The three added lines are gone. Original reflection texture remains.

**Prerequisites**

- **pair_09** from round 017

### Reversible 019 · Pair 10 · edit

Input round **0**. Editable masks: saucer_lip_right.

~~~text
Place one small roasted coffee bean on the open front-right part of the saucer. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_10** · One bean sits on the front-right saucer.

### Reversible 020 · Pair 10 · reverse

Input round **19**. Editable masks: saucer_lip_right.

~~~text
Remove the roasted coffee bean and its shadow and restore the original pale glaze underneath. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

**Expected checks**

- **pair_10** · The bean and its shadow are gone.

**Prerequisites**

- **pair_10** from round 019
