# Dashboard kit, version 1

A starting look for a dashboard: colours, type, spacing, corners and motion, with a sidebar, lists, chat, a message box, a question box, buttons and menus, on a laptop and a phone, in light and dark.

Open `sample.html` in a browser. It needs no server and no internet. Everything in it is made up.

| File | What it is |
| --- | --- |
| `DESIGN.md` | The rules: what each colour means, the sizes, the parts, the motion |
| `tokens.css` | Every colour, size and timing as a CSS variable |
| `sample.html` | The parts at work. Their CSS is in its `<style>` block |
| `inter.css` | The Inter font, built in |
| `OFL-Inter.txt` | The font's licence. It goes wherever `inter.css` goes |

## Copy it

Copy the whole folder into your product. It is a copy, not a link: change it as you like, and a later change to the kit doesn't reach yours.

```
cp -R docs/design-kits/dashboard path/to/your-product/design
```

Then load the two stylesheets, font first:

```html
<link rel="stylesheet" href="design/inter.css">
<link rel="stylesheet" href="design/tokens.css">
```

The parts aren't a library. Take the CSS you need from the `<style>` block in `sample.html`. Leave out the bar across the top (`.tools`): it only drives the sample.

Light and dark follow the computer. `<html data-mode="light">` or `data-mode="dark"` fixes one.

## Pick an accent

The accent is the "needs you" colour. Indigo is the default. To change it, replace these four lines in `tokens.css`. Each value is `light-dark(<light mode>, <dark mode>)`.

Blue:

```css
--needs: light-dark(#1a62d0, #74adff);
--needs-hover: light-dark(#134fab, #96c1ff);
--needs-tint: light-dark(#eef5ff, #0e1a2c);
--on-needs: light-dark(#ffffff, #06152e);
```

Teal:

```css
--needs: light-dark(#0a6f6c, #4fd1c5);
--needs-hover: light-dark(#085956, #7bded5);
--needs-tint: light-dark(#e9f7f5, #0a201e);
--on-needs: light-dark(#ffffff, #032421);
```

Mono (no colour; read what `DESIGN.md` says about it under Accent):

```css
--needs: light-dark(#000000, #ffffff);
--needs-hover: light-dark(#2d2d2d, #d9d9d9);
--needs-tint: light-dark(#f1f1f1, #1c1c1c);
--on-needs: light-dark(#ffffff, #000000);
```

The accent menu in `sample.html` shows each one. For your own colour, check that `--on-needs` on `--needs`, and `--needs` on `--page`, both have a contrast of 4.5:1 or more, in light and in dark. Keep it well away from the red of `--bad`, and don't use green: done is black or white here.

## Make it your own

1. Put your product's name and one line about it at the top of `DESIGN.md`.
2. Pick the accent, and change the `needs` values in `DESIGN.md` to match.
3. Replace the sample's words with your own places, lists and questions.
4. Say in `DESIGN.md` what your product shows that no other does, and add only the parts that needs.
5. Keep `DESIGN.md` and `tokens.css` saying the same thing.
