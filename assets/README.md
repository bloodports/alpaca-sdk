<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./header-dark.svg">
    <img src="./header-light.svg" width="400" alt="alpaca sdk">
  </picture>
</p>

# alpaca sdk / artwork

The **warrior** is the project emblem. Its lifted muzzle, swept ears and angled eye give the alpaca a forward stance. The public name is **alpaca sdk**. Use **bloodports / alpaca sdk** when the project appears alongside other bloodports packages.

[Share the square PNG](campaign/alpaca-sdk-1080x1080.png) · [GitHub preview](social-preview.png) · [Avatar](avatar.png) · [Vector emblem](alpaca.svg)

[![A crimson liquid alpaca with a glowing brow hovers over a black mirror. The banner reads “alpaca sdk”, “Native Alpaca SDK for Blood.” and “bloodports.org”.](campaign/marketing-banner-2400x1200.png)](campaign/marketing-banner-2400x1200.png)

## marks

| Use | Dark surface | Light surface | One color | Transparent PNGs |
| --- | --- | --- | --- | --- |
| Emblem | [Red](alpaca.svg) | [Red](alpaca.svg) | [White](emblem/alpaca-white.svg) · [Black](emblem/alpaca-black.svg) | [Sizes](emblem/png/) |
| Project logo | [SVG](header-dark.svg) | [SVG](header-light.svg) | [White](primary/alpaca-sdk-white.svg) · [Black](primary/alpaca-sdk-black.svg) | [Sizes](primary/png/) |
| Parent lockup | [SVG](ecosystem-dark.svg) | [SVG](ecosystem-light.svg) | [White](ecosystem/bloodports-alpaca-sdk-white.svg) · [Black](ecosystem/bloodports-alpaca-sdk-black.svg) | [Sizes](ecosystem/png/) |
| Square avatar | [PNG](avatar.png) · [SVG](avatar/avatar-on-dark.svg) | [PNG](avatar/avatar-on-light.png) · [SVG](avatar/avatar-on-light.svg) | | |

All lettering is outlined. The parent color lockups preserve the original bloodports artwork. Its plug and drop are reserved for the organization. Allow clear space of at least one quarter of the emblem height on each side. The solid-background avatars include that space for circular crops.

Use the emblem alone below 180 px of available width. The 16 px version has optical adjustments to keep the eye open. The transparent exports use the image height in pixels for sizing.

[16](emblem/png/alpaca-16.png) · [32](emblem/png/alpaca-32.png) · [64](icon.png) · [128](emblem/png/alpaca-128.png) · [256](emblem/png/alpaca-256.png) · [512](alpaca.png) · [1024](emblem/png/alpaca-1024.png) · [Favicon SVG](web/favicon.svg) · [ICO](web/favicon.ico) · [Touch icon](web/apple-touch-icon.png)

## campaign

| Placement | PNG | Editable SVG |
| --- | --- | --- |
| Messages and square posts | [1080 × 1080](campaign/alpaca-sdk-1080x1080.png) | [Layers](campaign/alpaca-sdk-1080x1080.svg) |
| Marketing banner | [2400 × 1200](campaign/marketing-banner-2400x1200.png) | [Layers](campaign/marketing-banner-2400x1200.svg) |
| GitHub social preview | [1280 × 640](social-preview.png) | [Layers](campaign/github-social-preview-1280x640.svg) |
| Social header | [1500 × 500](campaign/social-header-1500x500.png) | [Layers](campaign/social-header-1500x500.svg) |
| Text-free banner | [2400 × 1200](illustration/alpaca-liquid-2400x1200.png) | [Layers](illustration/alpaca-liquid-2400x1200.svg) |
| Original text-free illustration | [1254 × 1254](illustration/alpaca-liquid-1254x1254.png) | |

Each campaign SVG embeds the original square raster illustration. The logo, description and URL are independent vector layers. Keep the typography flat. The square PNG can be shared directly without granting repository access.

## studio

[Editable Blender scene](studio/alpaca-sdk.blend) · [3072 × 3072 text-free PNG](studio/alpaca-sdk-3072.png)

The studio version uses a closed 3D mesh built from the same [16-unit outline](alpaca.svg) as the flat emblem. It has a separate lighting treatment from the campaign illustration. The 16-bit render is suitable for cropping and color work.

Open the scene in Blender 5.2.6 LTS and render frame 1 with F12. The six collections separate the head, droplets, pool, lights, reflection cards and 85 mm camera. The luminous edge inside the eye uses the head material’s Emission Strength. The scene contains its geometry and materials and needs no external files or add-ons. The supplied render used Cycles on CPU with adaptive sampling, a maximum of 56 samples and denoising.

The artwork lives outside the Blood package. The installation helper copies the SDK and examples without these design files.

## benchmark graphics

[Throughput](campaign/alpaca-benchmarks.png) · [Peak memory and startup](campaign/alpaca-memory-startup.png) · [Build time and disk usage](campaign/alpaca-builds.png)

Each 1800 × 2250 PNG includes the Blood version recorded in the raw measurements. The [chart generator](../benchmarks/README.md#check-the-archived-reports-and-regenerate-the-graphics) produces layered SVGs and PNGs from the recorded Blacksmith results.

## repository

The root README uses this fragment. GitHub selects the logo for the reader’s color scheme. The light version is the fallback.

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
    <img src="./assets/header-light.svg" width="400" alt="alpaca sdk">
  </picture>
</p>
```

The [social preview](social-preview.png) is sized for GitHub’s repository settings. GitHub manages the preview separately from the README.

## type and color

Use the custom lowercase wordmark with **IBM Plex Mono SemiBold** for “sdk” and **Regular** for supporting copy. The organization tagline is “Everything runs in Blood.”

| Use | Value |
| --- | --- |
| Emblem, slash and cursor | Blood red `#DC1F3A` |
| Dark surface | Near-black `#090909` |
| Light surface | Warm off-white `#E3E1DD` |
| Secondary text on dark | Gray `#AAAAAA` |
| Single-color applications | `#000000` or `#FFFFFF` |

IBM Plex Mono © 2017 IBM Corp. [SIL Open Font License](credits/IBM-Plex-Mono-OFL.txt).

An independent bloodports project. No affiliation with or endorsement from Alpaca or the Blood language project.
