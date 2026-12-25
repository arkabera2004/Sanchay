import { FontAwesomeIcon, type FontAwesomeIconProps } from "@fortawesome/react-fontawesome";
import {
  faHouse,
  faFlag,
  faCirclePlay,
  faCube,
  faWarehouse,
  faSquareCheck,
  faChartLine,
  faCircle,
  faPlug,
  faFileLines,
  faBell,
  faComment,
  faBoxArchive,
  faTruck,
  faFileContract,
  faMagnifyingGlass,
  faXmark,
  faCheck,
  faTriangleExclamation,
  faCircleInfo,
  faChevronDown,
  faChevronRight,
  faArrowRotateLeft,
  faChartColumn,
  faHourglassHalf,
  faCalendarDays,
  faArrowUp,
  faBoxesStacked,
  faChartPie,
  faChartArea,
  faTruckFast,
  faClipboardList,
  faScaleBalanced,
} from "@fortawesome/free-solid-svg-icons";

/**
 * Central icon registry (R-SD-05.01). Every icon in the app is named here
 * once and referenced by semantic name via <AppIcon name="..." /> -
 * never imported from @fortawesome directly in a screen or component.
 */
export const ICONS = {
  home: faHouse,
  exceptions: faFlag,
  "weekly-run": faCirclePlay,
  items: faCube,
  depots: faWarehouse,
  proposals: faSquareCheck,
  "forecast-accuracy": faChartLine,
  "stock-policy": faCircle,
  "data-sources": faPlug,
  "audit-log": faFileLines,
  bell: faBell,
  "ask-bodham": faComment,
  "source-imms": faBoxArchive,
  "source-udm": faTruck,
  "source-ireps": faFileContract,
  search: faMagnifyingGlass,
  close: faXmark,
  check: faCheck,
  warning: faTriangleExclamation,
  info: faCircleInfo,
  "chevron-down": faChevronDown,
  "chevron-right": faChevronRight,
  undo: faArrowRotateLeft,
  send: faArrowUp,
  "agent-data-intake": faBoxArchive,
  "agent-demand-profiler": faChartColumn,
  "agent-forecaster": faChartLine,
  "agent-stock-policy": faTriangleExclamation,
  "agent-cover-monitor": faHourglassHalf,
  "agent-recoupment-planner": faCalendarDays,
  "analytics-inventory": faBoxesStacked,
  "analytics-abc-ved": faChartPie,
  "analytics-consumption": faChartArea,
  "analytics-vendors": faTruckFast,
  "analytics-orders": faClipboardList,
  "analytics-impact": faScaleBalanced,
} as const;

export type IconName = keyof typeof ICONS;

export function AppIcon({
  name,
  className,
  ...rest
}: { name: IconName } & Omit<FontAwesomeIconProps, "icon">) {
  return <FontAwesomeIcon icon={ICONS[name]} className={className} {...rest} />;
}
