# UI mockups (build, architecture stage)

For a product with a user interface (project profile `type`: mobile-app, web-app, desktop), show the user what the most frequent screens will look like **before** they confirm the architecture. This is a lean step, not a design studio: a few screens, quick to change.

## 1. Ground it
- **Existing app:** take colours, fonts, spacing and components from the code (theme files, design tokens, the component library), and start a changed screen from the screen as it is.
- **New app:** ask one question with 2–3 style directions, each with a short description and its fit with the product (for example "calm and clinical, like Apple Health" or "bold and energetic, like a gym app"). Recommend one. Respect platform conventions (Material 3 on Android, iOS Human Interface Guidelines) unless the user chose a custom look.

## 2. Draw
- **Screens:** the 3–5 most frequent daily flows from `product-summary.md`, for example Today, log a meal, log a set, history. Not every screen.
- **One file:** `mockups/v<N>/index.html` in the run folder, self-contained:
  - each screen in a phone frame (390 × 844) for mobile, or a desktop frame for web;
  - a light/dark toggle;
  - for each screen, its empty, filled and error or offline states where they differ;
  - a caption naming the requirement (R-n) it serves.
- **Realistic sample content** in the product's languages (for example Polish and English), never lorem ipsum. No real personal data.
- **Accessibility:** readable type sizes, touch targets of 44–48 pt or more, and contrast that passes WCAG AA.
- If a design or frontend skill is available in the session, you may use it for the visual direction. The output stays this one file.

## 3. Confirm with the architecture
Show the mockup page with the architecture explainer. The architecture confirmation then covers both. **Revise** draws `v<N+1>` beside the earlier version, never overwriting it, and says what changed. Record the confirmed version as a decision (D-n: "mockups v2 confirmed").

## 4. Use them
- The plan cites the confirmed mockup for each UI slice.
- Implementation follows the mockups for layout, hierarchy and states. Deviations needed in practice are listed in the slice notes.
- Testing compares end-to-end screenshots with the mockups and reports clear differences as findings.
