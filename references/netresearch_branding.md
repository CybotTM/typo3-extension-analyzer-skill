# Netresearch Branding Guidelines

## Color System

### Primary Colors
- **Turquoise**: `#2F99A4` (Primary brand color)
- **Orange**: `#FF4D00` (Accent color)

### Supporting Colors
- **Dark Grey**: `#333333` (Text, headers)
- **Light Grey**: `#CCCCCC` (Borders, dividers)
- **Background**: `#F8F9FA` (Light background)
- **White**: `#FFFFFF` (Cards, containers)

### Status Colors (Dashboard)
- **Success/Green**: `#28a745` (Compliant status)
- **Warning/Yellow**: `#ffc107` (Needs improvement)
- **Danger/Red**: `#dc3545` (Critical issues)
- **Neutral/Grey**: `#6c757d` (Archived, informational)

## Typography

### Font Families
- **Headlines**: Raleway (sans-serif)
  - Font weights: 700 (bold), 600 (semi-bold)
  - Use for: Page titles, section headers, navigation
  - Fallback: 'Helvetica Neue', Arial, sans-serif

- **Body Text**: Open Sans (sans-serif)
  - Font weights: 400 (regular), 600 (semi-bold)
  - Use for: Paragraphs, descriptions, body content
  - Fallback: Arial, sans-serif

- **Monospace**: Consolas, 'Courier New', monospace
  - Use for: Code snippets, extension keys, technical identifiers

### Font Sizes (Dashboard)
- Page title: 2rem (32px)
- Section headers: 1.25rem (20px)
- Body text: 1rem (16px)
- Small text: 0.875rem (14px)
- Code/technical: 0.9rem (14.4px)

## Logo Usage

### SVG Logo Implementation
The Netresearch logo should be implemented as inline SVG for optimal quality and color customization:

```svg
<svg viewBox="0 0 200 50" xmlns="http://www.w3.org/2000/svg">
  <!-- Turquoise 'N' icon -->
  <rect x="0" y="0" width="40" height="40" fill="#2F99A4" rx="4"/>
  <text x="20" y="30" font-family="Raleway, sans-serif"
        font-size="28" font-weight="700" fill="white"
        text-anchor="middle">N</text>

  <!-- Netresearch wordmark -->
  <text x="50" y="28" font-family="Raleway, sans-serif"
        font-size="24" font-weight="600" fill="#333333">
    netresearch
  </text>
</svg>
```

### Logo Placement
- **Dashboard header**: Left-aligned with page title
- **Reports**: Top-left corner or centered in header
- **Size**: Typically 150-200px wide, proportional height
- **Clear space**: Minimum 20px padding around logo

## Dashboard Design Patterns

### Layout Structure
```
┌─────────────────────────────────────────┐
│ [Logo] Dashboard Title                  │ ← Header (Turquoise background)
├─────────────────────────────────────────┤
│ Statistics Cards (White cards)          │ ← Summary section
├─────────────────────────────────────────┤
│ Controls: [Search] [Filter] [Sort]      │ ← Interactive controls
├─────────────────────────────────────────┤
│ Data Table (Striped rows)               │ ← Main content
│ • Column headers (Dark grey)            │
│ • Hover effects (Light turquoise)       │
│ • Status badges (Color-coded)           │
└─────────────────────────────────────────┘
```

### Component Styling

#### Cards (Statistics)
- Background: White
- Border: 1px solid #dee2e6
- Border-radius: 8px
- Box-shadow: 0 2px 4px rgba(0,0,0,0.1)
- Padding: 1.5rem

#### Buttons
- Primary: Background #2F99A4, text white
- Secondary: Background #FF4D00, text white
- Hover: Darken by 10%
- Border-radius: 4px
- Padding: 0.5rem 1rem

#### Tables
- Header: Background #f8f9fa, font-weight 600
- Row hover: Background rgba(47, 153, 164, 0.1)
- Borders: 1px solid #dee2e6
- Zebra striping: Alternating row colors

#### Badges/Status Indicators
- Border-radius: 4px
- Padding: 0.25rem 0.5rem
- Font-size: 0.875rem
- Font-weight: 600
- Text transform: uppercase

### Responsive Breakpoints
- Desktop: 1200px+
- Tablet: 768px - 1199px
- Mobile: < 768px

### Interactive Elements
- **Hover effects**: Smooth transitions (0.2s ease)
- **Focus states**: Outline color #2F99A4
- **Active states**: Darken by 15%
- **Tooltips**: Dark background with white text, 10px arrow

## Accessibility Requirements

### WCAG 2.1 AA Compliance
- Color contrast ratio: Minimum 4.5:1 for normal text
- Interactive elements: Minimum 44x44px touch target
- Focus indicators: Visible and high contrast
- Alt text: All images and icons must have descriptive alt text
- ARIA labels: Use for complex interactive components

### Keyboard Navigation
- Tab order: Logical and sequential
- Skip links: Provide "Skip to content" option
- Focus trapping: Modal dialogs trap focus appropriately

## HTML Document Structure

### Required Meta Tags
```html
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="[Project-specific description]">
<meta name="author" content="Netresearch">
```

### CSS Variable Definitions
```css
:root {
  --nr-turquoise: #2F99A4;
  --nr-orange: #FF4D00;
  --nr-dark-grey: #333333;
  --nr-light-grey: #CCCCCC;
  --nr-bg-light: #F8F9FA;
  --nr-white: #FFFFFF;
  --nr-success: #28a745;
  --nr-warning: #ffc107;
  --nr-danger: #dc3545;
  --nr-neutral: #6c757d;
}
```

## Dashboard-Specific Features

### Number Formatting
- Large numbers: Use k/M abbreviations (e.g., "970k" not "970,000")
- Decimals: Show one decimal place for abbreviated numbers (e.g., "1.2M")
- Remove trailing .0 (e.g., "1.0M" becomes "1M")

### Tooltips and Help Text
- Status badges: Hover shows detailed explanation
- N/A values: Hover shows reason (e.g., "Composer-only extension")
- Icons: Hover shows label text
- Implementation: Use HTML title attribute or custom tooltip component

### Data Visualization
- Use color coding consistently with status meanings
- Provide legends for color-coded elements
- Make interactive elements obvious (cursor changes, hover effects)

## File Organization

### Asset Structure
```
assets/
├── dashboard_template.html    # Base HTML template
├── logo.svg                   # Netresearch logo (if separate file)
└── styles.css                 # Optional external stylesheet
```

### Inline vs External Styles
- **Inline styles** (preferred for dashboards): All CSS embedded in HTML
- **External styles**: For multi-page projects or when reusing styles
- **Inline SVGs**: Preferred for logos and icons for portability

## Integration Notes

When integrating Netresearch branding:
1. Always use CSS variables for colors (enables theme switching)
2. Load Google Fonts (Raleway, Open Sans) via CDN or self-host
3. Test responsive design at all breakpoints
4. Validate accessibility with automated tools
5. Ensure print styles maintain brand identity
