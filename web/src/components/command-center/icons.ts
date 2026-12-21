/**
 * Central Icon Registry for `/command-center` (Font Awesome).
 *
 * Uses tree-shakeable named imports ONLY. Prefers `@fortawesome/free-regular-svg-icons`
 * (outlined / lighter visual weight) wherever an equivalent exists, and falls back to
 * `@fortawesome/free-solid-svg-icons` only for glyphs unavailable in Free Regular.
 *
 * Components should NEVER import directly from `@fortawesome/*`; they should render
 * `<AppIcon name="..." />` or `<IconButton icon="..." label="..." />`.
 */
import type { IconDefinition } from "@fortawesome/fontawesome-svg-core";
import {
  faBell,
  faCalendarDays,
  faChartBar,
  faCircleCheck,
  faCirclePlay,
  faCircleQuestion,
  faCloud,
  faEnvelope,
  faFileLines,
  faHouse,
  faMap,
  faMessage,
  faMoon,
  faPenToSquare,
  faTrashCan,
  faUser,
} from "@fortawesome/free-regular-svg-icons";
import {
  faArrowDown,
  faArrowLeft,
  faArrowRight,
  faArrowTrendUp,
  faArrowUp,
  faArrowUpRightFromSquare,
  faBars,
  faBolt,
  faBoxArchive,
  faCarSide,
  faCheck,
  faChevronDown,
  faChevronLeft,
  faChevronRight,
  faChevronUp,
  faCircleInfo,
  faCrosshairs,
  faDownload,
  faDroplet,
  faEllipsisVertical,
  faExpand,
  faFileCircleExclamation,
  faFilter,
  faGasPump,
  faGauge,
  faGear,
  faLayerGroup,
  faLink,
  faLocationDot,
  faMagnifyingGlass,
  faMinus,
  faPalette,
  faPhone,
  faPlus,
  faRoad,
  faRotateRight,
  faScrewdriverWrench,
  faSort,
  faTableCellsLarge,
  faTableColumns,
  faTemperatureThreeQuarters,
  faTriangleExclamation,
  faWandMagicSparkles,
  faWrench,
  faXmark,
} from "@fortawesome/free-solid-svg-icons";

export const icons = {
  // Navigation
  dashboard: faTableCellsLarge,
  vehicle: faCarSide,
  calendar: faCalendarDays,
  maintenance: faWrench,
  document: faFileLines,
  settings: faGear,
  home: faHouse,
  menu: faBars,
  panel: faTableColumns,

  // Actions
  search: faMagnifyingGlass,
  add: faPlus,
  minus: faMinus,
  edit: faPenToSquare,
  delete: faTrashCan,
  archive: faBoxArchive,
  download: faDownload,
  externalLink: faArrowUpRightFromSquare,
  refresh: faRotateRight,
  close: faXmark,
  check: faCheck,
  checkCircle: faCircleCheck,
  moreVertical: faEllipsisVertical,
  link: faLink,
  mail: faEnvelope,
  message: faMessage,
  phone: faPhone,
  claim: faFileCircleExclamation,

  // Direction
  arrowRight: faArrowRight,
  arrowLeft: faArrowLeft,
  arrowDown: faArrowDown,
  arrowUp: faArrowUp,
  trendUp: faArrowTrendUp,
  chevronDown: faChevronDown,
  chevronUp: faChevronUp,
  chevronLeft: faChevronLeft,
  chevronRight: faChevronRight,

  // System
  notification: faBell,
  user: faUser,
  info: faCircleInfo,
  warning: faTriangleExclamation,
  help: faCircleQuestion,
  fullscreen: faExpand,
  target: faCrosshairs,
  zoomIn: faPlus,
  zoomOut: faMinus,
  layers: faLayerGroup,
  play: faCirclePlay,
  cloud: faCloud,
  palette: faPalette,
  theme: faMoon,
  sparkle: faWandMagicSparkles,

  // Automotive / Fleet
  gauge: faGauge,
  fuel: faGasPump,
  tools: faScrewdriverWrench,
  road: faRoad,
  map: faMap,
  location: faLocationDot,
  temperature: faTemperatureThreeQuarters,
  voltage: faBolt,
  coolant: faDroplet,

  // Data
  chart: faChartBar,
  sort: faSort,
  filter: faFilter,
} satisfies Record<string, IconDefinition>;

export type IconName = keyof typeof icons;
