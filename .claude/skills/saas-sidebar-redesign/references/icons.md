# Inline nav icons

Simple stroke icons on a 24x24 grid. Render each as `<path v-for="d in icon" :d="d" />` inside an `<svg viewBox="0 0 24 24">` with `fill: none; stroke: currentColor`, as in `AppSidebar.vue`. Each icon is an array of path `d` strings.

Pick the closest meaning for each nav item. If nothing fits, use `generic`. Don't add an icon package.

```js
export const icons = {
  // Overview / home / dashboard: four tiles
  dashboard: ['M4 4h7v7H4z', 'M13 4h7v4h-7z', 'M13 10h7v10h-7z', 'M4 13h7v7H4z'],
  home: ['M3 11l9-7 9 7', 'M5 10v10h14V10', 'M10 20v-6h4v6'],

  // Inventory / products / stock: box
  inventory: ['M3 7l9-4 9 4-9 4-9-4z', 'M3 7v10l9 4 9-4V7', 'M12 11v10'],

  // Orders / list / purchases: clipboard with lines
  orders: ['M9 4h6v3H9z', 'M7 5H5v16h14V5h-2', 'M8 11h8', 'M8 15h8', 'M8 19h5'],

  // Finance / spending / billing: dollar in a circle
  finance: ['M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18z', 'M15 9.5c0-1.4-1.3-2.5-3-2.5s-3 1-3 2.3c0 3.2 6 1.8 6 5 0 1.4-1.3 2.7-3 2.7s-3-1.1-3-2.5', 'M12 5.5v1.5', 'M12 17v1.5'],

  // Forecast / analytics / trends: rising line
  forecast: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'],

  // Restocking / replenish / sync: two arrows in a loop
  restock: ['M20 11a8 8 0 0 0-14.5-4.5L4 8', 'M4 3v5h5', 'M4 13a8 8 0 0 0 14.5 4.5L20 16', 'M20 21v-5h-5'],

  // Reports / documents: page with bars
  reports: ['M6 3h9l4 4v14H6z', 'M14 3v5h5', 'M9 17v-3', 'M12 17v-6', 'M15 17v-4'],

  // Customers / users / team
  users: ['M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M2 21v-1a6 6 0 0 1 12 0v1', 'M16 3.5a4 4 0 0 1 0 7', 'M18 14a6 6 0 0 1 4 6v1'],

  // Calendar / schedule
  calendar: ['M4 6h16v15H4z', 'M4 10h16', 'M8 3v5', 'M16 3v5'],

  // Messages / support
  messages: ['M4 5h16v11H9l-5 4z'],

  // Settings: sliders
  settings: ['M4 6h10', 'M18 6h2', 'M16 4v4', 'M4 12h4', 'M12 12h8', 'M10 10v4', 'M4 18h12', 'M20 18h0', 'M18 16v4'],

  // Fallback: circle with a dot
  generic: ['M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18z', 'M12 11.5v1'],

  // Top-bar menu button: the shell renders it, visible only below 768px, to open the drawer
  menu: ['M4 6h16', 'M4 12h16', 'M4 18h16']
}
```
