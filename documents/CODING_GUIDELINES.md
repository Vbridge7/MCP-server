# Glanser Function Library — Coding Guidelines

> **Audience:** All developers contributing to or consuming `@glanser_tech/glanser-function-library-litium`.
> **Last updated:** 2026-03-23
> **Status:** Enforced

---

## Table of Contents

**Scope legend:** `📦 Library only` `🖥 Client only` `🌐 Both`

> Sections are ordered by **priority** — read top to bottom before starting work.

### 🔴 Foundation — Read First

| # | Section | Scope |
|---|---------|-------|
| 1 | [Git & Branching Structure](#20-git--pr-conventions) | 🌐 |
| 2 | [Local Development Setup — Library ↔ Client Link](#l-local-development-setup--library--client-link) | 🌐 |
| 3 | [Library ↔ Client Workflow](#w-library--client-workflow) | 🌐 |
| 4 | [Package Manager — Yarn Only](#2-package-manager--yarn-only) | 🌐 |
| 5 | [Pre-Commit Checks](#16-pre-commit-checks) | 🌐 |

### 🟡 Coding Standards — Required for Every File

| # | Section | Scope |
|---|---------|-------|
| 6 | [Absolute Imports — No Relative Paths](#3-absolute-imports--no-relative-paths) | 🌐 |
| 7 | [Links — No `<a>` Tags](#4-links--no-a-tags) | 🌐 |
| 8 | [Images — No `<img>` Tags](#5-images--no-img-tags) | 🌐 |
| 8b | [Add to Cart / Buy — Use `BuyButton`](#5b-add-to-cart--buy--use-buybutton) | 🌐 |
| 8c | [Price Display — Use `ProductCardPrice` or `ProductPrice`](#5c-price-display--use-productcardprice-or-productprice) | 🌐 |
| 9 | [SVG & Icons (Lucide first)](#6-svg--icons) | 🌐 |
| 10 | [Styling — Design System & Tailwind](#7-styling--design-system--tailwind) | 🌐 |
| 11 | [Text & Translations](#8-text--translations) | 🌐 |
| 12 | [TypeScript Conventions](#17-typescript-conventions) | 🌐 |

### 🟢 Block & Component Guidelines

| # | Section | Scope |
|---|---------|-------|
| 13 | [Block Component Pattern](#9-block-component-pattern) | 🌐 |
| 14 | [Field Naming Conventions](#10-field-naming-conventions) | 🌐 |
| 15 | [Color Field Standardization (TextOption only)](#10b-color-field-standardization) | 🌐 |
| 16 | [Before Editing a Block — Check the Block Registry](#11-before-editing-a-block--check-the-block-registry) | 🌐 |
| 17 | [GraphQL Fragment Guidelines](#15-graphql-fragment-guidelines) | 🌐 |

### 🔵 Library Infrastructure — Library Developers Only

| # | Section | Scope |
|---|---------|-------|
| 18 | [Template Map Guidelines](#12-template-map-guidelines) | 📦 Library only |
| 19 | [Bundle Map Guidelines](#13-bundle-map-guidelines) | 📦 Library only |

### ⚪ Client Project — Client Developers Only

| # | Section | Scope |
|---|---------|-------|
| 20 | [Client Portal — `.glanser-upgrade.json`](#14-client-portal--glanser-upgradejson) | 🖥 Client only |

### 📋 Reference

| # | Section | Scope |
|---|---------|-------|
| 21 | [Project Overview](#1-project-overview) | 🌐 |
| 22 | [Accessibility (a11y)](#18-accessibility-a11y) | 🌐 |
| 23 | [Performance Guidelines](#19-performance-guidelines) | 🌐 |
| 24 | [Checklist — Adding a New Component](#21-checklist--adding-a-new-component) | 🌐 |

---

## 1. Project Overview

This library is a **CLI/npx copy tool** — components are copied as source files into the consumer project. Nothing is imported from the package at runtime.

```
src/
├── components/        # React components
│   ├── blocks/        # GL-prefixed Litium blocks
│   ├── common/        # Shared UI components (GLImage, GLMedia, GLLinkButton…)
│   ├── icons/         # SVG icon components
│   └── …
├── models/            # TypeScript types
├── hooks/             # React hooks
├── contexts/          # React contexts
├── operations/        # GraphQL fragments & queries
├── services/          # Utility services
├── utils/             # Shared utilities (withVersioning, …)
└── litium-definitions/ # YAML field/block templates
scripts/
├── template-map.js    # Component → source mapping (used by CLI)
├── bundle-map.json    # Bundle groupings (used by CLI)
```

---

---

## L. Local Development Setup — Library ↔ Client Link

> **Applies to:** Library & Client Projects
> ⚠️ Run the link commands **once only**. Re-run only if you get an `npx authorization error`.

### Purpose

`yarn link` connects your local library directly to the client project so any change in the library is immediately available in the client — without publishing to npm.

### Step 1 — Link the library (run once in the library)

```bash
# Inside the library project root
cd frontend/glanser-function-library-litium
yarn link
```

This registers the package globally on your machine.

### Step 2 — Link in the client project (run once in client)

```bash
# Inside the client project root
yarn link @glanser_tech/glanser-function-library-litium
```

### Step 3 — Pull library changes into client (run after every library update)

```bash
# Inside the client project root — upgrades all components from the library
npx @glanser_tech/glanser-function-library-litium bundle upgrade client-portal --force
```

### When to re-run the link commands

Only re-run `yarn link` + `yarn link @glanser_tech/glanser-function-library-litium` when you see:

```
Error: npx authorization error
# or
Error: Cannot find module '@glanser_tech/glanser-function-library-litium'
```

### Full local workflow summary

```bash
# ── Library ───────────────────────────────────────────────────
cd frontend/glanser-function-library-litium
# ... make changes ...
yarn typecheck     # must pass
git commit                         # commit library changes first

# ── Client project ────────────────────────────────────────────
cd ../my-client-project
git stash                          # stash or commit any client-specific changes
npx @glanser_tech/glanser-function-library-litium bundle upgrade client-portal --force
git stash pop                      # restore client-specific changes
tsc --noEmit && yarn build         # must pass
git commit                         # commit upgrade changes
```

---

## W. Library ↔ Client Workflow

> **Applies to:** Library & Client Projects

This defines **where changes should start** and in which direction they flow.

### Rule: Always commit library first, then upgrade client

```
Library change  →  commit in library  →  upgrade client  →  commit in client
```

Never upgrade the client with uncommitted library changes. The commit in the library is the source of truth.

### Rule: Ensure client has no uncommitted changes before upgrade

Before running `bundle upgrade`, either **stash** or **commit** any client-specific customizations:

```bash
git stash                          # stash client-specific changes
npx @glanser_tech/glanser-function-library-litium bundle upgrade client-portal --force
git stash pop                      # restore after upgrade
```

### Where to start a change — decision table

> **Why this rule exists:** The library is the single source of truth for shared components. If styles or logic are changed only in the client, they get overwritten the next time `bundle upgrade` runs. If fields or YAML are changed only in the client, other client projects miss the update. Following the flow direction prevents drift between library and client.

| Type of change | Start in | Then |
|----------------|----------|------|
| New field definition | **Library** — add YAML, update fragment, component | Upgrade client |
| New page / route | **Library** — add page template, register in template map | Upgrade client |
| YAML definition change | **Library** | Upgrade client |
| New block component | **Library** | Upgrade client |
| Style / visual tweak | **Client project** — iterate fast, test visually | Copy to library |
| CSS / Tailwind class change | **Client project** | Copy to library |
| Bug fix | **Library** (if shared) / **Client** (if client-specific) | Upgrade if library |

### Copying styles from client → library

> **Why this rule exists:** Styles are faster to iterate visually in the client (live data, real browser). Once finalized, they must be copied back to the library so all future consumer projects get the same styling. The `// @ts-nocheck: __REMOVE_ON_COPY__` header and import cleanup prevent client-specific code from leaking into the generic library version.

When copying a styled component from the client project back into the library:

1. **Add the header line** as the very first line of the file:
   ```tsx
   // @ts-nocheck: __REMOVE_ON_COPY__
   ```
   This is removed automatically by the CLI when the component is copied to any consumer project.

2. **Replace any client project–specific imports** with library-relative absolute paths:
   ```tsx
   // ❌ Client project import
   import { MyHelper } from '@/utils/myHelper';

   // ✅ Library import (absolute, src-rooted)
   import { MyHelper } from 'utils/myHelper';
   ```

3. **Remove any client-specific logic** — the library version must be generic and reusable.

4. **Register** the component in `template-map.js` and `bundle-map.json`.

---

## 2. Package Manager — Yarn Only

**Always use `yarn`.** Never use `npm` or `npx` for package management in this project.

### ❌ Wrong

```bash
npm install
npm install some-package
npm run typecheck
npx some-tool
```

### ✅ Correct

```bash
yarn
yarn add some-package
yarn typecheck
yarn dlx some-tool
```

### Why

The project uses a `yarn.lock` file for deterministic installs. Mixing `npm` and `yarn` corrupts the lock file, leading to inconsistent dependency trees across team members and CI — meaning code that works on one machine silently fails on another.

| Task | Command |
|------|---------|
| Install dependencies | `yarn` |
| Add a package | `yarn add <package>` |
| Add a dev package | `yarn add -D <package>` |
| Remove a package | `yarn remove <package>` |
| Run a script | `yarn <script-name>` |
| Run a one-off tool | `yarn dlx <tool>` |
| Check outdated | `yarn outdated` |

---

## 3. Absolute Imports — No Relative Paths

All imports inside `src/` must use **absolute paths rooted at `src/`**. Relative paths (`./`, `../`, `../../`) are **forbidden**.

The `tsconfig.json` has `"baseUrl": "."` and path aliases `@/*` → `src/*`, `~/*` → `src/*`.

### ❌ Wrong

```tsx
import { GLImage } from '../../components/common/GLImage';
import { Block } from '../models/block';
import Link from './Link';
```

### ✅ Correct

```tsx
import { GLImage } from 'components/common/GLImage';
import { Block } from 'models/block';
import Link from 'components/Link';
```

### Why

This library is a **copy tool** — components are copied as source files into the consumer project at a different directory depth. A relative import like `../../components/Link` that works in the library will resolve to the wrong path (or fail entirely) once the file is copied into a consumer project folder. Absolute imports rooted at `src/` always resolve correctly regardless of where the file ends up, because the consumer project sets the same `"baseUrl": "."` in its own `tsconfig.json`.

---

## 4. Links — No `<a>` Tags

**Never** use raw `<a>` HTML anchor tags. Always use the custom `Link` component from `components/Link`.

### ❌ Wrong

```tsx
<a href="/products" className="text-brand-dark">
  View Products
</a>

<a href={item.url} target="_blank" rel="noopener noreferrer">
  {item.title}
</a>
```

### ✅ Correct

```tsx
import Link from 'components/Link';

<Link href="/products" className="text-brand-dark">
  View Products
</Link>

<Link href={item.url ?? '#'} target="_blank" rel="noopener noreferrer">
  {item.title}
</Link>
```

### Why avoid `<a>` and use `components/Link`?

| | Raw `<a>` | `components/Link` |
|--|-----------|-------------------|
| Navigation | Full page reload — browser fetches the entire page from the server | Client-side navigation — only fetches new page data, no full reload → faster UX |
| Prefetch | N/A | `prefetch={false}` by default — prevents Next.js silently prefetching every visible link (saves unnecessary network requests) |
| API | Standard HTML | Identical to Next.js `Link` |

`components/Link` wraps Next.js `Link` with `prefetch={false}` by default to prevent unnecessary network requests. The API is identical to Next.js `Link`.

### Important rules

| Rule | Detail |
|------|--------|
| Always provide `href` | Use `href={value ?? '#'}` when the URL is optional |
| External links | Use the spread pattern — never set `target` and `rel` as separate ternary props |
| Email components | Email templates (`.tsx` files under `components/emails/`) are the **only** exception — they must use raw `<a>` tags because emails render plain HTML |
| HTML `<link>` element | The `<link>` tag for stylesheets in `<head>` is **not** an anchor — never replace it |

### External link pattern

Use a conditional spread so `target` and `rel` are only added for external URLs. Never use separate ternary props — they add `target="_self"` unconditionally, which is verbose and can interfere with loaders like `NextTopLoader`.

**❌ Wrong**
```tsx
<Link
  href={url}
  target={isExternalLink(url) ? '_blank' : '_self'}
  rel={isExternalLink(url) ? 'noopener noreferrer' : undefined}
>
```

**✅ Correct**
```tsx
const isExternalLink = (url: string) =>
  url.startsWith('http://') || url.startsWith('https://');

<Link
  href={url}
  {...(isExternalLink(url) && { target: '_blank', rel: 'noopener noreferrer' })}
>
```

---

## 5. Images — No `<img>` Tags

**Never** use raw `<img>` HTML tags or the old `components/Image` wrapper (deleted). Always use `GLImage` from `components/common/GLImage`.

### Why avoid `<img>` and use `GLImage`?

| | Raw `<img>` | `GLImage` |
|--|-------------|-----------|
| Image format | Loads original file (PNG, JPG, full size) | Automatically converts to **WebP/AVIF** — smaller file, faster load |
| Lazy loading | ❌ Loads immediately even if off-screen | ✅ Lazy loads by default — only loads when entering the viewport |
| Layout shift (CLS) | ❌ Page jumps when image loads (bad Core Web Vitals) | ✅ Reserves space before load — zero layout shift |
| Responsive sizes | ❌ Same large image on all screen sizes | ✅ Serves correctly sized image per device (`sizes` prop) |
| Litium image format | Manual URL extraction from `ImageItem` object | ✅ Accepts `ImageItem` directly — no manual extraction needed |
| Error / fallback | Broken icon in browser | ✅ Shows `ImageThumbnail` automatically on load error |
| `baseUrl` support | Manual string concatenation | ✅ Built-in `baseUrl` prop for Litium image server URLs |

### ❌ Wrong

```tsx
import Image from 'components/Image'; // DELETED — do not use

<img src={product.images[0].url} alt={product.name} className="w-full h-full object-cover" />

<img
  src={imageUrl}
  alt={alt}
  onError={(e) => { (e.target as HTMLImageElement).src = '/fallback.png'; }}
/>
```

### ✅ Correct — Litium image object (most common)

```tsx
import { GLImage } from 'components/common/GLImage';

// Pass the full Litium image item directly
<GLImage
  image={product.images[0]}
  objectFit="cover"
  wrapperClassName="w-full h-48"
/>
```

### ✅ Correct — fill mode (default)

```tsx
// Parent must have position:relative and explicit dimensions
<div className="relative h-48 w-full overflow-hidden">
  <GLImage
    image={slide.image.item}
    fill            // default: true
    objectFit="cover"
    sizes="(max-width: 768px) 100vw, 50vw"
  />
</div>
```

### ✅ Correct — fixed dimensions

```tsx
<GLImage
  image={variant.images[0]}
  fill={false}
  width={64}
  height={80}
  objectFit="contain"
  className="mix-blend-multiply"
  wrapperClassName="h-20 w-16"
/>
```

### ✅ Correct — plain URL string (AI/external source)

When only a plain URL string is available (not a Litium image object):

```tsx
<GLImage
  image={{ url: hit.imageUrl, alt: hit.title || '' }}
  objectFit="cover"
  wrapperClassName="h-12 w-12"
/>
```

### ✅ Correct — with baseUrl (Litium image server)

```tsx
import { useWebsite } from 'contexts/websiteContext';

const { website } = useWebsite();

<GLImage
  image={product.images[0]}
  baseUrl={website.imageServerUrl}
  objectFit="cover"
/>
```

### GLImage key props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `image` | `ImageItem` | **required** | Litium image object `{ url, alt?, dimension?, filename? }` |
| `baseUrl` | `string` | — | Litium image server URL prefix |
| `fill` | `boolean` | `true` | Use Next.js `fill` mode (parent must have `position: relative`) |
| `objectFit` | `CSSProperties['objectFit']` | `'cover'` | CSS object-fit |
| `wrapperClassName` | `string` | — | Classes applied to the wrapper `<div>` |
| `className` | `string` | — | Classes applied to the `<img>` inside |
| `width` / `height` | `number` | from image | Required when `fill={false}` |
| `sizes` | `string` | `'100vw'` | Responsive sizes hint |
| `priority` | `boolean` | `false` | Eager load (above the fold images) |
| `fadeIn` | `boolean` | `false` | Fade-in animation on load |

### Null/undefined guards

`GLImage` calls `isValidImageItem(image)` internally and returns `null` when the image is invalid. For conditional rendering where you want a placeholder fallback:

```tsx
// GLImage handles load errors internally (shows ImageThumbnail)
// Guard at the call site only when you have a custom fallback
{product.images?.[0] ? (
  <GLImage image={product.images[0]} objectFit="cover" />
) : (
  <ImageThumbnail className="h-full w-full" />
)}

// When image might be undefined/null, always guard the prop:
{logoItem && <GLImage image={logoItem} objectFit="contain" />}
```

### Template map dependency

Every template that uses `GLImage` must declare `'gl-image'` in its `dependencies` array in `scripts/template-map.js`:

```js
'my-component': {
  // ...
  dependencies: ['use-translations', 'gl-image'],
},
```

---

## 5b. Add to Cart / Buy — Use `BuyButton`

> **Applies to:** Library & Client Projects

**NEVER render a raw `<button>` or custom element for add-to-cart or buy actions. Always use the `BuyButton` component.**

`BuyButton` handles cart mutation, loading state, authentication checks, and quantity logic in one place. Rolling a custom button duplicates this logic across components, causes inconsistency, and breaks when cart behaviour changes.

### ✅ Correct

```tsx
import BuyButton from 'components/BuyButton';

<BuyButton articleNumber={product.articleNumber} />
```

### ❌ Never do this

```tsx
// Raw button — forbidden for cart/buy actions
<button onClick={() => addToCart(product.articleNumber)}>Add to cart</button>
<button onClick={handleBuy}>Buy now</button>
```

### Template map dependency

Every template that uses `BuyButton` must declare `'buy-button'` in its `dependencies` array in `scripts/template-map.js`:

```js
'my-component': {
  // ...
  dependencies: ['buy-button'],
},
```

---

## 5c. Price Display — Use `ProductCardPrice` or `ProductPrice`

> **Applies to:** Library & Client Projects

**NEVER format or render prices manually. Always use the dedicated price components.**

| Component | Use when |
|-----------|----------|
| `ProductCardPrice` | Product cards and compact list views — reads VAT preference from cart context automatically |
| `ProductPrice` | Product detail pages and complex price layouts — accepts raw price values and currency info for full control |

Both components handle VAT toggling, discount/campaign price display, currency formatting, and strikethrough original prices consistently.

### ✅ Correct — product card context

```tsx
import ProductCardPrice from 'components/price/ProductCardPrice';
import { ProductPriceItem } from 'models/price';

<ProductCardPrice price={product.price} />
```

### ✅ Correct — product detail / custom layout

```tsx
import ProductPrice from 'components/price/ProductPrice';

<ProductPrice
  discountPrice={price.discountPrice}
  originalPrice={price.originalPrice}
  showOriginalPrice
  currency={currency}
/>
```

### ❌ Never do this

```tsx
// Manual formatting — forbidden
<span>{price.toFixed(2)} {currencySymbol}</span>
<p>{new Intl.NumberFormat().format(price)}</p>
```

### Template map dependency

Declare the correct key in `scripts/template-map.js` depending on which component you use:

```js
// For ProductCardPrice
dependencies: ['product-card-price']

// For ProductPrice (components/price/ProductPrice.tsx)
dependencies: ['product-price-with-campaign']
```

---

## 6. SVG & Icons

> **Applies to:** Library & Client Projects

### Why Lucide and not custom SVGs?

Lucide provides a consistent 24×24 stroke-based icon set used across all components. Using a different icon library or writing raw inline SVGs for every component creates visual inconsistency (different stroke widths, sizes, styles) and increases bundle size unnecessarily. A single shared library means one install, one update, one consistent look. Custom SVGs are only justified when Lucide genuinely has no equivalent — not for preference.

### Decision tree — which icon to use?

```
Need an icon?
    │
    ▼
Check Lucide Icons  →  https://lucide.dev/icons/
    │
    ├─ Found it?  →  ✅ Use Lucide directly
    │
    └─ Not found?
            │
            ├─ It's an image placeholder / no-image state?
            │       →  ✅ Use <ImageThumbnail /> from components/icons/ImageThumbnail
            │
            └─ Truly custom icon?
                    →  ✅ Create custom SVG component in components/icons/
                          following the Lucide SVG spec (24×24, stroke-based)
```

### 1. Lucide icons — preferred for all standard icons

As per the new React guidelines, **Lucide** ([lucide.dev/icons](https://lucide.dev/icons/)) is the standard icon library.

```tsx
// ✅ Correct — use Lucide directly
import { Trash2, ChevronRight, ShoppingCart, Heart, X } from 'lucide-react';

<Trash2 className="text-red-500" size={20} />
<ChevronRight className="ml-1 h-4 w-4" />
<ShoppingCart size={18} />
```

### 2. No-image / placeholder state — use ImageThumbnail

When an image fails to load or is unavailable, use the `ImageThumbnail` component (not a custom SVG, not an `<img>` tag):

```tsx
import ImageThumbnail from 'components/icons/ImageThumbnail';

// ✅ Correct
{product.images?.[0] ? (
  <GLImage image={product.images[0]} objectFit="cover" />
) : (
  <ImageThumbnail className="h-full w-full" />
)}
```

> `GLImage` already renders `ImageThumbnail` automatically on image load error. Only add it manually when there is no image at all.

### 3. Custom SVG icons — only when Lucide has no match

If the required icon does not exist in Lucide, create a custom component following the Lucide spec (24×24 viewBox, stroke-based, `currentColor`):

```tsx
// src/components/icons/MyCustomIcon.tsx
import { IconProps } from 'components/icons/types';

const MyCustomIcon: React.FC<IconProps> = ({
  className = '',
  size = 24,
  color = 'currentColor',
}) => (
  <svg
    xmlns="http://www.w3.org/2000/svg"
    width={size}
    height={size}
    viewBox="0 0 24 24"
    fill="none"
    stroke={color}
    strokeWidth={2}
    strokeLinecap="round"
    strokeLinejoin="round"
    className={className}
  >
    {/* paths matching Lucide style */}
  </svg>
);

export default MyCustomIcon;
```

1. Create file in `src/components/icons/`
2. Register in `scripts/template-map.js`
3. Document in `CHANGELOG.md`

### ❌ Never do this

```tsx
// Inline SVG in a component file — forbidden
<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20">
  <path d="M12 2L2 7l10 5 10-5-10-5z"/>
</svg>

// Old custom icon when Lucide has the equivalent
import TrashIcon from 'components/icons/TrashIcon';  // use Trash2 from lucide-react instead
```

### SVG upgrade rule

When updating a component that uses an old custom icon that now has a Lucide equivalent, replace it with the Lucide import. Document the change in `CHANGELOG.md`.

---

## 7. Styling — Design System & Tailwind

**Never** use inline styles, hardcoded pixel values, or hardcoded color names/hex values. Use Tailwind utility classes and design system tokens exclusively.

### Why follow the design system?

This library serves **multiple client projects**. If each developer picks their own colors, spacing, or font sizes, every project looks different and becomes impossible to maintain as a single library. The design system defines tokens (`--color-primary`, `--color-brand-dark`, etc.) once — all projects share them. When the design system updates a color, every component inheriting that token updates automatically. Hardcoded values (`#FF5733`, `40px`) never update and create permanent visual drift.

### Design System — Consult Before Adding Colors

> ⚠️ **Do NOT add a new color or spacing value without consulting the responsible design system person first.**

This project follows a centralized design system. All colors, typography sizes, spacing, and shadow values are defined as CSS custom properties in `src/styles/theme.css`. Using an arbitrary color that is not in the design system creates visual inconsistency across projects.

**If you need a color that does not exist:**
1. Check `src/styles/theme.css` — it may already exist under a different name
2. If it does not exist, **open a discussion with the design system owner** before adding it
3. Never hardcode hex, rgb, or named colors in components

### ❌ Wrong — hardcoded colors

```tsx
<div style={{ color: '#FF5733' }}>
<div className="text-[#1A2B3C]">
<div style={{ backgroundColor: 'rgb(26, 43, 60)' }}>
<div className="bg-red-500">   {/* only if not in design system */}
```

### ✅ Correct — design system tokens

```tsx
<div className="text-brand-dark">
<div className="bg-primary">
<div className="text-campaign-price">
<div className="border-secondary-2">
```

**Never** use inline styles or hardcoded pixel values. Use Tailwind utility classes exclusively.

### ❌ Wrong

```tsx
<div style={{ height: '40px', padding: '16px', color: '#FF5733' }}>
<div style={{ marginTop: '24px', backgroundColor: 'var(--color-brand)' }}>
```

### ✅ Correct

```tsx
<div className="h-10 p-4 text-primary">
<div className="mt-6 bg-brand-dark">
```

### Custom values

If a custom value is absolutely necessary, add it to `src/styles/theme.css` in the `@theme` block:

```css
/* src/styles/theme.css */
@theme {
  --color-brand-dark: #1A2B3C;
  --spacing-custom: 42px;
}
```

Then use it as a Tailwind class: `bg-brand-dark`, `mt-[var(--spacing-custom)]`.

### Class prefix

All library-specific utility classes use the `gfl-` prefix (e.g. `gfl-image`, `gfl-image-wrapper`) to avoid collisions in the consumer project.

---

## 8. Text & Translations

**Never** hardcode user-facing strings. All text must come from the translation system or be data-driven.

### Why

Client projects are often **multi-language**. A hardcoded English string like `"Add to Cart"` cannot be translated — it appears in English for every language, breaking the site for non-English users. The translation system (`useTranslations` / `translate`) reads text from Litium's text definitions, which editors can update per language without any code change. Hardcoded strings also make copy changes (wording updates, rebranding) require a developer deployment instead of a content editor update.

### ❌ Wrong

```tsx
<button>Add to Cart</button>
<h1>Welcome to our store</h1>
<p>No products found</p>
```

### ✅ Correct — client component

```tsx
'use client';
import { useTranslations } from 'hooks/useTranslations';

const MyComponent = () => {
  const t = useTranslations();
  return <button>{t('cart.addtocart')}</button>;
};
```

### ✅ Correct — server component

```tsx
import { translate } from 'utils/translate';
import { get as getWebsite } from 'services/websiteService.server';

const MyServerComponent = async () => {
  const website = await getWebsite();
  return <button>{translate('cart.addtocart', website.texts)}</button>;
};
```

### ✅ Correct — data-driven text (always acceptable)

```tsx
<h2>{product.name}</h2>
<p>{fields.blockTitle}</p>
```

### Translation key registration

Add new translation keys to the appropriate YAML file in `src/litium-definitions/texts/`:

```yaml
# src/litium-definitions/texts/mycomponent.yaml
mycomponent.title: "My Component Title"
mycomponent.description: "Description text here"
```

Register the YAML in `relatedDefinitions.texts` in `template-map.js`:

```js
'my-component': {
  relatedDefinitions: {
    texts: ['mycomponent.yaml'],
  },
},
```

---

## 9. Block Component Pattern

All Litium block components **must** follow this structure:

```tsx
// src/components/blocks/GLMyBlock.tsx
// @ts-nocheck: __REMOVE_ON_COPY__
'use client';

import { withVersioning } from 'utils/withVersioning';
import { Block } from 'models/block';
import { TextOption } from 'models/option';
import { NavigationLink } from 'models/navigation';
import { useTranslations } from 'hooks/useTranslations';
import Link from 'components/Link';
import { GLImage } from 'components/common/GLImage';

// 1. Extend Block with typed fields
export interface GLMyBlockProps extends Block {
  fields: {
    blockTitle?: string;
    backgroundColor?: TextOption;   // Color fields use TextOption
    navigationLink?: NavigationLink;
    image?: { item: ImageItem };
    isFullWidth?: boolean;          // Use isFullWidth, not fullWidthBlock
  };
}

// 2. Base component
const BaseGLMyBlock: React.FC<GLMyBlockProps> = ({ fields }) => {
  const t = useTranslations();

  return (
    <div
      className="w-full p-6"
      style={{ backgroundColor: fields.backgroundColor?.value }} // only for dynamic CSS values
    >
      {fields.blockTitle && (
        <h2 className="text-2xl font-semibold">{fields.blockTitle}</h2>
      )}

      {fields.image?.item && (
        <GLImage
          image={fields.image.item}
          objectFit="cover"
          wrapperClassName="h-64 w-full"
        />
      )}

      {fields.navigationLink?.url && (
        <Link href={fields.navigationLink.url} className="text-brand-dark">
          {fields.navigationLink.text || t('block.readmore')}
        </Link>
      )}
    </div>
  );
};

// 3. Wrap with withVersioning HOC
export const GLMyBlock = withVersioning(BaseGLMyBlock, 'GLMyBlock');
export default GLMyBlock;
```

### Rules

| Rule | Detail |
|------|--------|
| `'use client'` | Required for all block components (Next.js App Router) |
| `// @ts-nocheck: __REMOVE_ON_COPY__` | Must be first line — removed when copied to consumer project |
| `withVersioning` HOC | Always wrap the export for component metadata tracking |
| `fields` object | Always typed — never use `any` for `fields` |
| Color/size fields | Use `TextOption` type; access value as `fields.colorField?.value` |
| Link fields | Use `NavigationLink` type |
| Image fields | Use `{ item: ImageItem }` and render with `<GLImage>` |
| HTML content | Sanitize with `DOMPurify` before rendering with `dangerouslySetInnerHTML` |

---

## 10. Field Naming Conventions

Litium field names must follow these conventions consistently across YAML definitions, GraphQL fragments, and TypeScript interfaces.

### Layout fields

| ✅ Correct name | ❌ Old/wrong name | Description |
|-----------------|-------------------|-------------|
| `isFullWidth` | `fullWidthBlock`, `FullWidthBlock` | Boolean toggle for full-width layout |

### Button/CTA fields

| ✅ Correct name | ❌ Old/wrong name | Description |
|-----------------|-------------------|-------------|
| `buttonTextColor` | `buttonFontColor`, `btnFontColor` | Button label text color |
| `buttonBackgroundColor` | `buttonBgColor`, `btnBgColor` | Button fill color |
| `buttonText` | `buttonLabel`, `btnText` | Button label string |

### General naming rules

- Use **camelCase** for all field names in TypeScript interfaces and GraphQL fragments
- Use **PascalCase** for YAML field/template filenames (`IsFullWidth.yaml`, `ButtonTextColor.yaml`)
- Boolean fields: prefix with `is` or `show` (`isFullWidth`, `showTitle`, `isActive`)
- Color fields: always use `TextOption` type (value comes from Litium)
- Image fields: always typed as `{ item: ImageItem }` or `PointerMediaImageItem`

---

---

---

## 10b. Color Field Standardization

> **Applies to:** Library & Client Projects

### TextOption only — no plain text for colors

Previously some blocks used a plain `string` field alongside a `TextOption` for colors. This is now standardized: **all color fields must use `TextOption` only**.

| ❌ Old pattern | ✅ New standard |
|----------------|-----------------|
| `textColor: string` + `textColorOption: TextOption` | `textColor: TextOption` |
| `backgroundColor: string` | `backgroundColor: TextOption` |
| Separate text and option fields for the same color | Single `TextOption` field |

### How TextOption works

`TextOption` is a Litium type that stores both the display name and the CSS value:

```ts
interface TextOption {
  name: string;   // Human-readable label (e.g. "Brand Dark")
  value: string;  // CSS value — a Tailwind class OR a hex color
}
```

Always access the CSS value via `?.value`:

```tsx
// ❌ Wrong
<div style={{ color: fields.textColor }}>

// ✅ Correct
<div className={fields.textColor?.value}>        // when value is a Tailwind class
<div style={{ color: fields.textColor?.value }}> // when value is a hex/CSS color
```

### Adding a new color option

1. **Consult the design system owner first** before adding a new color option
2. Add the color to `src/styles/theme.css` as a CSS custom property
3. Add the Tailwind class or CSS value to the Litium field option list in the YAML definition
4. Never hardcode hex values directly in component code

### Reference implementation — GLCarouselSplitBanner

`GLCarouselSplitBanner` (built for Kids Concept) is the canonical example of a well-structured, flexible block that follows all current standards. **Use it as a reference when building new blocks.**

#### What makes it a good reference

The block is designed to be **configurable and reusable across different clients** without creating a new block for each variation:

```tsx
export interface GLCarouselSplitBannerProps extends Block {
  fields: {
    // Layout control — switch sides without a new block
    mediaPosition?: TextOption;          // 'left' | 'right'

    // Ratio control — adjust proportions per client
    splitRatio?: TextOption;             // e.g. '50/50', '60/40', '40/60'

    // Carousel behavior
    carouselAutoScrollInterval?: number; // milliseconds, 0 = disabled
    showArrows?: boolean;
    showNextSlide?: boolean;
    nextSlideRatio?: TextOption;         // how much of next slide to peek

    // Colors — TextOption only
    backgroundColor?: TextOption;
    textColor?: TextOption;
    buttonTextColor?: TextOption;        // ✅ buttonTextColor, not buttonFontColor

    // Layout
    isFullWidth?: boolean;               // ✅ isFullWidth, not fullWidthBlock
  };
  slides: CarouselSlide[];
}
```

#### Design principles demonstrated

| Principle | How GLCarouselSplitBanner applies it |
|-----------|--------------------------------------|
| **One block, many layouts** | `mediaPosition` switches left/right — no duplicate block needed |
| **Configurable ratios** | `splitRatio` and `nextSlideRatio` use `TextOption` with predefined options |
| **Behavior as fields** | `showArrows`, `showNextSlide`, `carouselAutoScrollInterval` are Litium-editable |
| **TextOption for colors** | All color fields use `TextOption`, never plain strings |
| **Standard naming** | `isFullWidth`, `buttonTextColor` — not old field names |

#### Keep blocks configurable, avoid complexity

```
✅ Good: Add a TextOption field to control layout variation
✅ Good: Add a boolean field to show/hide a section
❌ Bad:  Duplicate an entire block just to change one value
❌ Bad:  Add 10+ fields when 3 would cover all real use cases
```

> **Rule:** If a change only requires a new field option or boolean toggle → add it to the existing block.
> If the change fundamentally alters the block's purpose or structure → create a new block.

---

## 11. Before Editing a Block — Check the Block Registry

> ⚠️ **Before modifying any existing block component, you MUST check the block registry spreadsheet to understand which projects and pages use that block.**

**Block Registry:**
[https://docs.google.com/spreadsheets/d/1zXui8_jlwMnyjVFrTqgT0746Qm5hdUfd/edit?gid=1851484797#gid=1851484797](https://docs.google.com/spreadsheets/d/1zXui8_jlwMnyjVFrTqgT0746Qm5hdUfd/edit?gid=1851484797#gid=1851484797)

### Why this matters

A block in this library is shared across multiple client projects. A change that seems safe in one project may break layout, data binding, or Litium field mappings in another project that uses the same block.

### Process before editing

1. **Open the block registry spreadsheet** and find the block you intend to modify
2. **Note every project** that uses the block and which pages/templates it appears in
3. **Contact the responsible developer** for each affected project before making the change
4. **Agree on the change scope** — is it a patch (safe everywhere), a new field (additive), or a breaking change (requires coordinated update across projects)?
5. **Update the spreadsheet** after the change with the new version or notes

### When to raise a discussion

| Type of change | Action required |
|----------------|----------------|
| Fixing a bug (no interface change) | Note in spreadsheet, inform affected projects |
| Adding an optional field | Note in spreadsheet, inform affected projects |
| Renaming a field | **Breaking** — coordinate with ALL projects before merging |
| Removing a field | **Breaking** — coordinate with ALL projects before merging |
| Changing field type | **Breaking** — coordinate with ALL projects before merging |
| Adding a required field | **Breaking** — coordinate with ALL projects before merging |

---

## 12. Template Map Guidelines

> **Applies to:** Library only

`scripts/template-map.js` is the **single source of truth** for the CLI. Every component file must have an entry here.

### Entry structure

```js
// scripts/template-map.js

'my-component-key': {
  // Display name (PascalCase)
  name: 'MyComponent',

  // Human-readable description (shown in CLI list)
  description: 'Short description of what this component does',

  // One of: 'blocks' | 'components' | 'hooks' | 'contexts' | 'services' | 'models' | 'examples' | 'pages'
  category: 'components',

  // Path relative to package root
  source: 'src/components/MyComponent.tsx',

  // Default destination in consumer project
  defaultDestination: 'components/MyComponent.tsx',

  // GraphQL fragments (relative to src/operations/fragments/)
  fragments: ['blocks/MyComponent.ts'],

  // Other template keys this component depends on (auto-installed by CLI)
  dependencies: [
    'use-translations',
    'with-versioning',
    'gl-image',          // ← Required if component uses GLImage
    'some-model',
  ],

  // External npm packages the consumer project needs
  packageDependencies: [
    { package: 'isomorphic-dompurify', version: '^2.28.0' },
  ],

  // Litium YAML definitions to copy to the backend
  relatedDefinitions: {
    fields: ['FieldName.yaml'],       // src/litium-definitions/blocks/fields/
    templates: ['MyBlock.yaml'],       // src/litium-definitions/blocks/fieldTemplates/
    texts: ['mycomponent.yaml'],       // src/litium-definitions/texts/
  },
},
```

### Rules

1. **Every new file must have an entry.** The CLI cannot install a component that has no template map entry.

2. **Declare ALL dependencies.** If your component imports `GLImage`, `useTranslations`, a model, a hook, or any other library file — it must be listed in `dependencies`. The CLI uses this to auto-install everything the component needs.

3. **Use `gl-image` when using GLImage.**
   ```js
   dependencies: ['with-versioning', 'use-translations', 'gl-image'],
   ```

4. **Always declare YAML definitions in `relatedDefinitions`.**
   For every newly added component, all associated YAML files **must** be registered:
   - **Website text YAML** → `relatedDefinitions.texts`
   - **Field YAML** → `relatedDefinitions.fields`
   - **Field template YAML** → `relatedDefinitions.templates`

   ```js
   relatedDefinitions: {
     fields: ['MyBlockTitle.yaml', 'MyBlockColor.yaml'],  // src/litium-definitions/blocks/fields/
     templates: ['MyBlock.yaml'],                          // src/litium-definitions/blocks/fieldTemplates/
     texts: ['myblock.yaml'],                              // src/litium-definitions/texts/
   },
   ```

   If any of these are missing from `relatedDefinitions`, the CLI will not copy them to the backend when the consumer runs `setup`. The component will be broken on the consumer side.

5. **Duplicate keys.** The map may have duplicate keys if the same component appears in multiple sections (e.g. different categorisation contexts). Both must be kept in sync.

6. **Remove entries when files are deleted.** If `Image.tsx` is deleted, remove its template map entry.

7. **Key naming convention.** Use `kebab-case`. Block components use the `gl-` prefix:
   - `gl-hero-banner-block`
   - `gl-image`
   - `compare-widget`
   - `newsletter-card`

---

## 13. Bundle Map Guidelines

> **Applies to:** Library only

`scripts/bundle-map.json` groups related templates into named bundles installable with a single `bundle install` command.

### Entry structure

```json
{
  "my-bundle-name": {
    "name": "Human Readable Bundle Name",
    "description": "What this bundle provides",

    "blocks": [
      "gl-hero-banner-block",
      "gl-text-block"
    ],
    "components": [
      "product-card",
      "mini-cart"
    ],
    "hooks": [
      "use-translations",
      "use-products"
    ],
    "contexts": [
      "website-context",
      "cart-context"
    ],
    "services": [
      "image-service"
    ],
    "models": [
      "products-model"
    ],
    "utils": [
      "with-versioning"
    ],
    "config": [
      "theme-css"
    ]
  }
}
```

### Category keys

| Key | Maps to template category |
|-----|--------------------------|
| `blocks` | `category: 'blocks'` |
| `components` | `category: 'components'` |
| `hooks` | `category: 'hooks'` |
| `contexts` | `category: 'contexts'` |
| `services` | `category: 'services'` |
| `models` | `category: 'models'` |
| `utils` | `category: 'utils'` |
| `config` | `category: 'config'` |
| `examples` | `category: 'examples'` |
| `pages` | `category: 'pages'` |

### Rules

1. **Only reference keys that exist in `template-map.js`.** Invalid keys silently skip during install.
2. **Every new main component must be added to the bundle map.** When you add a new component to `template-map.js`, also add its key to the appropriate bundle in `bundle-map.json`. This ensures consumers can install it via `bundle install` or receive it during `bundle upgrade`.
3. **New bundles** should have a clear, scoped purpose. Avoid catch-all bundles.
4. **Dependencies are not needed here** — they are resolved via `template-map.js` automatically.
5. **Bundle names** use `kebab-case` (e.g. `ecommerce-basics`, `content-blocks`, `client-portal`).

### Checklist — After Adding a New Component

| Step | Action | File |
|------|--------|------|
| ✅ 1 | Add component entry with all fields | `scripts/template-map.js` |
| ✅ 2 | Declare website text YAML in `relatedDefinitions.texts` | `scripts/template-map.js` |
| ✅ 3 | Declare field YAML(s) in `relatedDefinitions.fields` | `scripts/template-map.js` |
| ✅ 4 | Declare field template YAML in `relatedDefinitions.templates` | `scripts/template-map.js` |
| ✅ 5 | List all component dependencies in `dependencies` | `scripts/template-map.js` |
| ✅ 6 | Add component key to correct bundle | `scripts/bundle-map.json` |

---

---

## 14. Client Portal — `.glanser-upgrade.json`

> **Applies to:** Client projects only

When running `bundle upgrade` on a client portal project, some components may have been intentionally customized and should **not** be overwritten by the library upgrade.

The `.glanser-upgrade.json` file in the client project root allows developers to skip specific components during an upgrade.

### File format

```json
// <client-project-root>/.glanser-upgrade.json
{
  "skip": [
    "gl-hero-banner-block",
    "product-card",
    "mini-cart"
  ]
}
```

### Rules

1. **Add a component to `skip`** when it has been customized in the client project and the customization should be preserved across library upgrades.
2. **Document why** each entry is skipped with a comment in the project's own `NOTES.md` or `CHANGELOG.md` — `.glanser-upgrade.json` has no comment support.
3. **Review the skip list periodically.** If the library version of a skipped component has been significantly improved, coordinate with the project team on whether to re-adopt it.
4. **Never commit `.glanser-upgrade.json` to the library repository** — it belongs only in client projects.

### Example workflow

```bash
# Normal upgrade — overwrites all bundle components
yarn dlx @glanser_tech/glanser-function-library-litium bundle upgrade ecommerce-basics

# With .glanser-upgrade.json — skips listed components automatically
yarn dlx @glanser_tech/glanser-function-library-litium bundle upgrade ecommerce-basics
# › Skipping product-card (listed in .glanser-upgrade.json)
# › Skipping mini-cart (listed in .glanser-upgrade.json)
# › Updated gl-hero-banner-block ✓
```

---

## 15. GraphQL Fragment Guidelines

Every block component that fetches data needs a matching GraphQL fragment.

### File location

```
src/operations/fragments/
├── blocks/           # Block component fragments
│   ├── GLTextBlock.ts
│   ├── GLHeroBannerBlock.ts
│   └── …
├── products/
│   ├── productCard.ts
│   └── index.ts
└── …
```

### Fragment structure

```ts
// src/operations/fragments/blocks/GLMyBlock.ts
import { gql } from '@apollo/client';

export const GL_MY_BLOCK_FRAGMENT = gql`
  fragment GLMyBlock on GLMyBlock {
    fields {
      blockTitle
      backgroundColor {
        value
        name
      }
      isFullWidth
      image {
        item {
          url
          alt
          filename
          dimension {
            width
            height
          }
        }
      }
      navigationLink {
        url
        text
        target
      }
    }
  }
`;
```

### Rules

1. Always request `url`, `alt`, `filename`, and `dimension { width height }` for image fields.
2. Always request `value` and `name` for `TextOption` fields.
3. Always request `url`, `text`, and `target` for link fields.
4. Register the fragment file in `template-map.js` under `fragments`.
5. Keep fragment names matching the component name (`fragment GLMyBlock on GLMyBlock`).

---

---

## 16. Pre-Commit Checks

Before committing or raising a PR, **all checks must pass**. Never commit code that fails type checking or build.

| Check | Library | Client project |
|-------|:-------:|:--------------:|
| `yarn typecheck` | ✅ Required | — |
| `tsc --noEmit` | — | ✅ Required |
| `yarn build` | — | ✅ Required |

### Library project only

Run inside `frontend/glanser-function-library-litium/`:

```bash
yarn typecheck   # TypeScript check
```

Both must pass with **zero errors** before committing.

### Client project only

Run inside the client project root:

```bash
tsc --noEmit     # TypeScript — type check only, no output
yarn build       # Full Next.js build
```

### Why `yarn build` in client projects?

`tsc --noEmit` only checks types. `yarn build` (Next.js) additionally catches:
- Missing environment variables
- Invalid Next.js page/layout exports
- Import resolution errors not caught by TypeScript alone
- Static generation failures

> 💡 Consider adding these as a git pre-commit hook via `husky` in the client project.

---

## 17. TypeScript Conventions

### No `any` in component interfaces

```tsx
// ❌ Wrong
export interface MyBlockProps {
  fields: any;
}

// ✅ Correct
export interface MyBlockProps extends Block {
  fields: {
    blockTitle?: string;
    backgroundColor?: TextOption;
  };
}
```

### Null/undefined safety

```tsx
// ❌ Wrong — will throw if navigationLink is undefined
<Link href={fields.navigationLink.url}>

// ✅ Correct — always guard optional fields
<Link href={fields.navigationLink?.url ?? '#'}>

// ❌ Wrong — image prop requires ImageItem, not ImageItem | undefined
<GLImage image={product.images?.[0]} />

// ✅ Correct — guard before passing
{product.images?.[0] && <GLImage image={product.images[0]} />}
```

### Type imports

Use `import type` for type-only imports to keep bundle size clean:

```tsx
import type { Block } from 'models/block';
import type { TextOption } from 'models/option';
```

---

---

## 18. Accessibility (a11y)

All components must meet **WCAG 2.1 AA** standards.

### Rules

```tsx
// ❌ Wrong — icon-only button with no label
<button onClick={handleDelete}>
  <TrashIcon />
</button>

// ✅ Correct — aria-label on icon-only interactive elements
<button onClick={handleDelete} aria-label={t('button.delete.aria')}>
  <TrashIcon />
</button>

// ❌ Wrong — div used as a button
<div onClick={handleClick} className="cursor-pointer">Click me</div>

// ✅ Correct — semantic button element
<button type="button" onClick={handleClick}>Click me</button>

// ❌ Wrong — image with no alt
<GLImage image={product.images[0]} />

// ✅ Correct — GLImage uses image.alt automatically; override when needed
<GLImage image={product.images[0]} alt={product.name} />

// ✅ Correct — decorative image (empty alt suppresses screen reader)
<GLImage image={decorativeImage} alt="" />
```

### Checklist

- [ ] All interactive elements are keyboard-navigable (`Tab`, `Enter`, `Space`)
- [ ] Icon-only buttons have `aria-label`
- [ ] Images have meaningful `alt` text (or `alt=""` for decorative images)
- [ ] Color is never the sole means of conveying information
- [ ] Focus styles are visible (do not remove `outline` without a replacement)
- [ ] Form fields have associated `<label>` elements

---

## 19. Performance Guidelines

### Lazy loading images

`GLImage` sets `loading="lazy"` by default. Use `priority={true}` only for **above-the-fold** images (hero banners, LCP candidates):

```tsx
// Hero banner — loads eagerly
<GLImage image={fields.heroImage.item} priority={true} fill />

// Product card in a list — lazy load (default)
<GLImage image={product.images[0]} fill objectFit="contain" />
```

### No heavy libraries for simple tasks

```tsx
// ❌ Wrong — importing a full date library for one format
import moment from 'moment';
const formatted = moment(date).format('YYYY-MM-DD');

// ✅ Correct — use the existing FormattedDate component or native Intl
import FormattedDate from 'components/FormattedDate';
<FormattedDate date={new Date(dateString)} />
```

### Avoid `useEffect` for derived state

```tsx
// ❌ Wrong — unnecessary effect + state
const [fullName, setFullName] = useState('');
useEffect(() => {
  setFullName(`${user.firstName} ${user.lastName}`);
}, [user]);

// ✅ Correct — compute during render
const fullName = `${user.firstName} ${user.lastName}`;
```

### No `console.log` in committed code

```tsx
// ❌ Wrong
console.log('product data:', product);
console.log('DEBUG fields:', fields);

// ✅ Correct — remove all debug logs before committing
```

---

## 20. Git & PR Conventions

> **Applies to:** Library & Client Projects

### Branching structure

```
main        →  Production  (stable only — no direct commits)
staging     →  Staging / QA
develop     →  Integration branch  (all features merge here first)
feature/*   →  New features  (branch from develop → merge back to develop)
bugfix/*    →  Bug fixes     (branch from develop → merge back to develop)
hotfix/*    →  Production fixes  (branch from main → merge back to main, staging & develop)
```

### Flow diagram

```
feature/my-feature
        │
        ▼
    develop  ──────────►  staging  ──────────►  main
                                              (production)

hotfix/critical-fix
        │  (from main)
        ▼
      main  →  also merge back to staging & develop
```

### Branch naming

```bash
feature/gl-carousel-split-banner    # New block / feature
feature/add-isFullWidth-field       # Field addition
bugfix/compare-widget-null-image    # Bug fix
hotfix/checkout-crash-production    # Production hotfix
chore/update-dependencies           # Tooling / deps
docs/update-coding-guidelines       # Documentation only
refactor/remove-relative-imports    # Refactor, no behavior change
```

### Rules

- **Never commit directly to `main` or `staging`** — always use a PR
- **Never commit directly to `develop`** for features — always use a `feature/*` branch
- `hotfix/*` branches must be merged back into **all three**: `main`, `staging`, and `develop`
- Delete feature branches after merge
- PR title must describe the change clearly (not "WIP" or "fix")

### Commit messages

Use the **Conventional Commits** format:

```
feat(GLCarouselSplitBanner): add MediaPosition and SplitRatio fields
fix(GLImage): guard against undefined image item
chore(deps): upgrade next to 15.2.0
docs: update coding guidelines with git branching structure
refactor: replace all relative imports with absolute paths
style(GLTextBlock): replace inline style with Tailwind class
```

| Prefix | When to use |
|--------|-------------|
| `feat` | New component, new field, new capability |
| `fix` | Bug fix |
| `chore` | Tooling, dependencies, config |
| `docs` | Documentation only |
| `refactor` | Code change with no behavior change |
| `style` | Tailwind / CSS changes only |
| `test` | Adding or updating tests |

### PR rules

1. **Library:** `yarn typecheck` must pass
2. **Client:** `tsc --noEmit && yarn build` must pass
3. **No direct pushes to `main`** — always via PR with at least one review
4. **Link the block registry row** in the PR description when modifying an existing block
5. **Update `CHANGELOG.md`** with the version bump and change description
6. **One logical change per PR** — do not mix unrelated features

---

## 21. Checklist — Adding a New Component

Use this checklist every time you add a new component to the library.

### Before you start

- [ ] Checked the [Block Registry spreadsheet](https://docs.google.com/spreadsheets/d/1zXui8_jlwMnyjVFrTqgT0746Qm5hdUfd/edit?gid=1851484797#gid=1851484797) — confirmed no other project is impacted
- [ ] Consulted the responsible person if modifying an existing block
- [ ] Consulted the design system owner if adding new colors or spacing values

### Component file

- [ ] Created in the correct `src/components/` subdirectory
- [ ] First line: `// @ts-nocheck: __REMOVE_ON_COPY__`
- [ ] `'use client'` directive for client components
- [ ] No relative imports (`./` or `../`) — absolute paths only
- [ ] No `<a>` tags — using `<Link>` from `components/Link`
- [ ] No `<img>` tags — using `<GLImage>` from `components/common/GLImage`
- [ ] No inline SVG — using icon components from `components/icons/`
- [ ] No inline styles — Tailwind classes only
- [ ] No hardcoded colors or hex values — design system tokens only
- [ ] No hardcoded text — using `useTranslations` or `translate()`
- [ ] No `console.log` statements
- [ ] TypeScript interfaces fully typed (no `any` in `fields`)
- [ ] Block components wrapped with `withVersioning` HOC
- [ ] Uses `isFullWidth` (not `fullWidthBlock`)
- [ ] Uses `buttonTextColor` (not `buttonFontColor`)
- [ ] Accessibility: icon-only buttons have `aria-label`, images have `alt`
- [ ] Above-the-fold images use `priority={true}` on `GLImage`

### Supporting files

- [ ] YAML field definitions created in `src/litium-definitions/blocks/fields/`
- [ ] YAML block template created in `src/litium-definitions/blocks/fieldTemplates/`
- [ ] YAML text translations created/updated in `src/litium-definitions/texts/`
- [ ] GraphQL fragment created in `src/operations/fragments/blocks/` using fragment-first approach

### Registration

- [ ] Entry added to `scripts/template-map.js` with ALL dependencies listed
- [ ] `'gl-image'` in dependencies if component uses `GLImage`
- [ ] Fragment file listed under `fragments` in template map entry
- [ ] YAML files listed under `relatedDefinitions` in template map entry
- [ ] `scripts/bundle-map.json` updated if component belongs to an existing bundle

### Pre-commit

- [ ] `yarn typecheck` passes in the library project
- [ ] `tsc --noEmit` passes in the client project
- [ ] `yarn build` passes in the client project

### Documentation

- [ ] `CHANGELOG.md` updated with new version entry
- [ ] `package.json` version bumped
- [ ] `README.md` updated with component documentation (if public-facing)
- [ ] Block Registry spreadsheet updated with new block / changes

---

## Quick Reference

```
Rule                              Answer                                         Scope
───────────────────────────────────────────────────────────────────────────────────────
Package manager               →   yarn  (never npm)                             Both
Anchor / navigation link      →   import Link from 'components/Link'            Both
Image display                 →   import { GLImage } from 'components/common/GLImage'  Both
No-image placeholder          →   import ImageThumbnail from 'components/icons/ImageThumbnail'  Both
Video display                 →   import { GLMedia } from 'components/common/GLMedia'  Both
Standard icons                →   import { Trash2, X } from 'lucide-react'      Both
Custom icon (not in Lucide)   →   Create in components/icons/ following Lucide spec  Both
HTML sanitization             →   import DOMPurify from 'isomorphic-dompurify'  Both
Translations (client)         →   import { useTranslations } from 'hooks/useTranslations'  Both
Translations (server)         →   import { translate } from 'utils/translate'   Both
Versioning HOC                →   import { withVersioning } from 'utils/withVersioning'  Both
Color fields                  →   TextOption only (never plain string)           Both
Full-width field name         →   isFullWidth  (not fullWidthBlock)              Both
Button color field name       →   buttonTextColor  (not buttonFontColor)        Both
Imports                       →   Absolute from src/ root  (never ./ or ../)    Both
New color / spacing value     →   Consult design system owner → add to theme.css  Both
Block configurable reference  →   GLCarouselSplitBanner                         Both
Before editing a block        →   Check block registry + consult team           Both
Template map                  →   scripts/template-map.js                       Library only
Bundle map                    →   scripts/bundle-map.json                       Library only
Skip component on upgrade     →   Add to .glanser-upgrade.json                  Client only
Library pre-commit check      →   yarn typecheck                                Library only
Client pre-commit check       →   tsc --noEmit && yarn build                    Client only
GraphQL data fetching         →   Fragments first, compose queries from fragments  Both
Feature branch target         →   develop  (never commit directly to main)       Both
Hotfix target                 →   main → merge back to staging & develop         Both
```

---

*This document is maintained by the Glanser development team. For questions or proposed changes, open a discussion before editing.*
