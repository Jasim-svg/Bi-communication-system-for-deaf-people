# Sign Image Assets

Place sign language GIF or PNG images in this directory.
Filenames must match those referenced in `modules/text_to_sign/converter.py`.

## Expected Files (examples)

| Filename | Sign |
|----------|------|
| `hello.gif` | Hello |
| `thank_you.gif` | Thank you |
| `please.gif` | Please |
| `letter_a.gif` | Letter A |
| `letter_b.gif` | Letter B |
| ... | ... |

## Free Sign Language GIF Sources
- https://www.handspeak.com (download individual sign GIFs)
- https://www.lifeprint.com (ASL dictionary with images)
- https://www.signasl.org (searchable ASL videos)

## Notes
- Recommended size: 300×300 px minimum
- GIF format preferred for animation; PNG accepted for static images
- The frontend will display a fallback message if an image is missing
