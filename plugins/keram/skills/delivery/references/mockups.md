# UI mockups (build and develop, design stage)

Show the user what the screens will look like **before** anything is planned or built against them. A lean step, not a design studio: a few screens, quick to change. Two stops in build (the direction, then the mockups); develop has one (the mockups, §5).

## 1. Direction (first stop)
- **Existing app:** take colours, fonts, spacing and components from the code (theme files, design tokens, the component library), and start a changed screen from the screen as it is. State the direction in one line ("follows the existing theme in `<path>`") and ask the user to confirm it.
- **New app:** offer 2–3 style directions, each with a short description, a small swatch strip (palette and type sample, in `mockups/direction/index.html`) and its fit with the product (for example "calm and clinical, like Apple Health" or "bold and energetic, like a gym app"). Recommend one. Respect platform conventions (Material 3 on Android, iOS Human Interface Guidelines) unless the user chose a custom look.
- Ask: **<recommended direction> (Recommended)** / <the others> / Revise (the user describes it). On the answer: record it as a D-n, `keram-state approve <run> confirm-direction`, gate `design direction-confirmed passed`.

## 2. Draw
- **Screens:** the 3–5 most frequent daily flows from `product-summary.md`, for example Today, log a meal, log a set, history. Not every screen. The moment from `scope.md` gets the most care.
- **One file:** `mockups/v<N>/index.html` in the run folder, self-contained:
  - each screen in a phone frame (390 × 844) for mobile, or a desktop frame for web;
  - a light/dark toggle;
  - for each screen, its empty, filled and error or offline states where they differ; every empty state shows the next step;
  - a caption naming the requirement (R-n) it serves.
- **Real content, real art:** realistic sample content in the product's languages (for example Polish and English), never lorem ipsum, gray boxes or emoji standing in for icons. No real personal data.
- **Accessibility:** readable type sizes, touch targets of 44–48 pt or more, and contrast that passes WCAG AA.
- If a design or frontend skill is available in the session, you may use it for the visual direction. The output stays this one file.

## 3. Confirm (second stop)
Show the mockup page (open it in the user's browser panel if their instructions name one). Ask: **Confirm these mockups (Recommended)** / Revise (the user says what) / Stop. **Revise** draws `v<N+1>` beside the earlier version, never overwriting it, and says what changed; count it with `keram-state retry <run> revise-design`. On confirmation: record the version as a D-n ("mockups v2 confirmed"), `keram-state approve <run> confirm-mockups`, gate `design mockups-confirmed passed`.

## 4. Use them
- The plan cites the confirmed mockup for each UI slice.
- Implementation follows the mockups for layout, hierarchy and states. Deviations needed in practice are listed in the slice notes and shown in the slice demo.
- Testing compares end-to-end screenshots with the mockups, side by side, and the user confirms the comparison (`H/references/build-test.md` §3).

## 5. Develop
At standard and complex depth, develop runs a design stage after discover:
- **The change touches what users see** (a new screen, a changed layout, new states): draw only the affected screens, starting from the screens as they are (take a screenshot first), in `mockups/v<N>/index.html` with a before/after view. Follow §2 and §3; the direction is the existing app's, so there's no direction stop.
- **No visible UI change:** gate `design mockups-confirmed not_applicable --reason "no user-visible UI change"`.

Then `keram-state advance <run>`. The plan cites the mockup, and verify compares the built screens with it.
