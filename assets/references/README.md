# iPhone Duo screen protector dimensions and sources

**For the two-piece Apple iPhone Duo Case, start with B.** The 74.9 × 111.2 mm dimensions describe the protector. Your case opening needs to be larger in both directions, with room at the corners.

![Two outer-screen outlines with the hinge on the left. A measures 77.17 by 112.28 mm. B measures 74.9 by 111.2 mm.](iphone-duo-fit-comparison.svg)

Use the [printable PDFs](../../templates/) for cutting. This diagram compares the outlines at the same scale, but its displayed size depends on your screen.

## Where the sizes come from

| Reference | How it informed the templates |
| --- | --- |
| Apple, [iPhone Duo dimensional drawings](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-duo.pdf#page=2), sheet 1, PDF page 2, September 9, 2026 | A uses the width and height of the active outer display. The drawing also shows which corners are closest to the hinge. |
| Apple, [iPhone Duo Case](https://www.apple.com/shop/product/mkr84zm/a/iphone-duo-case-navy-blue), product overview | Identifies the two-piece polycarbonate case with a front rim that B is designed to clear. |
| ZEERA, [ClariFit Pro Apple Case Edition](https://zeerawireless.com/products/zeera-clarifit-pro-iphone-duo-apple-case-screen-protector), compatibility and sizing | B uses the published width and height of this case-friendly protector. The template transfers those dimensions to cuttable film. Never cut tempered glass. |
| Apple, [Accessory Design Guidelines for Apple Devices](https://developer-mdn.apple.com/accessories/Accessory-Design-Guidelines.pdf#page=76), sections 7.1.4 and 7.1.5, October 30, 2026 | Both patterns use one continuous piece of clear film over the outer screen, including the camera area. Leave the inner folding screen uncovered. |

The [dimension table](dimensions.csv) separates published sizes from calculated differences. The diagram and table are original project files. The links point to the publishers’ documents and product pages, checked December 29, 2026.

## How to check the fit

- Print at **100%**. Check the horizontal 100 mm scale and the vertical 1 inch scale with a ruler.
- Fit the front frame first. Measure the narrowest part of the opening in each direction. Then lay the paper cutout on the closed phone with the hinge on your left.
- If a corner touches the frame, adjust the paper and check again before cutting film. The 2.27 mm width difference and 1.08 mm height difference compare the two patterns. The gap around your case depends on its frame.

## Notes for makers

The [PDF generator](../../tools/generate.py) defines the cut line in millimetres. Measure through the center of the outline. Its corners use approximate cubic Bézier curves. Both patterns share the broad right-hand curves. B extends the small hinge-side curves 14% farther along the adjoining edges to give the frame a little more room. This adjustment applies only to those curves.
