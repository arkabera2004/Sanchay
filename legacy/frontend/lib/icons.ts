/**
 * Icon registry: one concept → one Font Awesome icon, wrapped by <AppIcon>.
 * No component should import @fortawesome/* directly except AppIcon.
 *
 * Font Awesome's free tier only ships a handful of glyphs in the "regular"
 * (outline) style; everything else falls back to "solid" at the same
 * optical size, per the design spec's fallback rule. Icons actually
 * available in regular are marked below; everything else is solid.
 */
import type { IconDefinition } from "@fortawesome/fontawesome-svg-core";
import {
  faBell,
  faCalendar,
  faCircleQuestion,
  faCirclePlay,
  faCloud,
  faEnvelope,
  faFileLines,
  faMap,
  faPenToSquare,
  faTrashCan,
} from "@fortawesome/free-regular-svg-icons";
import {
  faArrowDown,
  faArrowLeft,
  faArrowRight,
  faArrowTrendUp,
  faArrowsRotate,
  faArrowUp,
  faArrowUpRightFromSquare,
  faBookOpen,
  faBoxArchive,
  faBoxOpen,
  faBullseye,
  faChartLine,
  faCheck,
  faChevronDown,
  faChevronLeft,
  faChevronRight,
  faChevronUp,
  faCircleInfo,
  faClock,
  faDownload,
  faEllipsisVertical,
  faExpand,
  faFilter,
  faGaugeHigh,
  faGear,
  faHouse,
  faLayerGroup,
  faLink,
  faMagnifyingGlass,
  faMagnifyingGlassMinus,
  faMagnifyingGlassPlus,
  faMinus,
  faMoon,
  faPlus,
  faRightFromBracket,
  faScaleBalanced,
  faSliders,
  faSun,
  faSort,
  faTrain,
  faTriangleExclamation,
  faTruck,
  faWandMagicSparkles,
  faWarehouse,
  faXmark,
} from "@fortawesome/free-solid-svg-icons";

export const icons = {
  // Navigation
  dashboard: faGaugeHigh,
  item: faBoxOpen,
  depot: faWarehouse,
  exceptions: faTriangleExclamation,
  forecast: faChartLine,
  policy: faSliders, // deviation: brief says "gauge" but dashboard already owns that glyph
  proposals: faFileLines,
  runs: faLayerGroup,
  bodham: faWandMagicSparkles,
  rulebook: faBookOpen,
  benchmark: faScaleBalanced,
  settings: faGear,
  home: faHouse,

  // Actions
  search: faMagnifyingGlass,
  add: faPlus,
  edit: faPenToSquare,
  delete: faTrashCan,
  download: faDownload,
  externalLink: faArrowUpRightFromSquare,
  refresh: faArrowsRotate,
  close: faXmark,
  check: faCheck,
  moreVertical: faEllipsisVertical,
  filter: faFilter,
  sort: faSort,

  // Direction
  arrowUp: faArrowUp,
  arrowDown: faArrowDown,
  arrowLeft: faArrowLeft,
  arrowRight: faArrowRight,
  chevronUp: faChevronUp,
  chevronDown: faChevronDown,
  chevronLeft: faChevronLeft,
  chevronRight: faChevronRight,

  // System
  notification: faBell,
  info: faCircleInfo,
  help: faCircleQuestion,
  sun: faSun,
  moon: faMoon,
  logout: faRightFromBracket,
  fullscreen: faExpand,
  target: faBullseye,
  zoomIn: faMagnifyingGlassPlus,
  zoomOut: faMagnifyingGlassMinus,
  map: faMap,
  calendar: faCalendar,
  archive: faBoxArchive,
  link: faLink,
  mail: faEnvelope,
  cloud: faCloud,
  play: faCirclePlay,
  minus: faMinus,

  // Domain
  wagon: faTrain,
  transfer: faTruck,
  leadTime: faClock,
  trend: faArrowTrendUp,
} satisfies Record<string, IconDefinition>;

export type IconName = keyof typeof icons;

export const iconSizes = {
  xs: 12,
  sm: 14,
  md: 16,
  lg: 18,
  xl: 20,
  "2xl": 24,
  "3xl": 28,
} as const;

export type IconSize = keyof typeof iconSizes;
