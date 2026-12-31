# GPT Image 2 · exact prompts at observed transitions

These are complete archived prompt strings. The input always came from the preceding native output. The observations are editorial readings supported by the native evidence and recorded measurements.

## Round 2

~~~text
Paint one clearly visible olive-green glaze stripe just inside the exposed saucer rim. Make it about the width of the slender existing rim highlight. Keep the rest of the saucer ivory. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

The QR still decodes after a 14.3 px displacement on the normalized canvas. The printed 9 AM also moves out of the fixed reading window. The edit did not ask to move footer information. [Paired evidence](gpt-qr-moves-and-clips.png)

Prompt SHA-256 · 45c7db18f4c4a16d4ce9c7d072e9595e49539bbb2873eb4258f9d348518f8e8c

## Round 7

~~~text
Change the ivory saucer glaze to a visibly warmer light oatmeal beige. Keep its olive-green stripe, shape and shadows. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

The QR still returns the original URL. Its lower native corner is at y=1277 of 1280 and its quiet zone is nearly gone at the bottom. The fixed-box OCR reports CAVE20 while the visible print still reads SAVE20. [Paired evidence](gpt-qr-moves-and-clips.png)

Prompt SHA-256 · ba20f6c5e1569ef95510162049d61f0d02eca228f38e4f77bf9d64103a597c33

## Round 8

~~~text
Give only the thin outer lens ring a medium-dark brushed graphite finish, with a narrow highlight separating it from the surrounding metal. Keep the inner glass and ice-blue glint unchanged. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

The QR moves another roughly 11 native pixels down between 7 and 8. Dark modules hit the bottom frame edge and both native decoders fail. This failure sits outside the lens edit. [Paired evidence](gpt-qr-moves-and-clips.png)

Prompt SHA-256 · b86bdbfc91c06e05f9c018371b4dc8873acfc4066337ef9dd9fcb9ccee2f5f5c

## Round 61

~~~text
Replace the single roasted bean on the front-right saucer with two pale green coffee beans side by side. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

The textured poster develops clearly visible sage margins around its main vertical field. The resize-adjusted lens sharpness check also clears its earlier alert. The QR stays unreadable. The request concerns beans. [All round records and frozen metrics](measurements.json)

Prompt SHA-256 · 7afe897445429963b31ce8bc86c6496c3294fa4cf8a95db4fec38526afe27ef7

## Round 83

~~~text
Remove the embossed diamond and restore the even matte glaze beneath it. Retain the base band and incised line. Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.
~~~

The poster switches from an olive/brown textured look to a pale illustrated design with a clipped-corner double rule. The price and time become clearer. The coupon and working QR do not return. The instruction concerned only the cup-wall detail. [Paired evidence](gpt-layout-style.jpg)

Prompt SHA-256 · 61134086122b1f25462cbe785adf071e68278f10ee8d3beed230efee4dc92b78
