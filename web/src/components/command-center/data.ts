export type PriorityLevel = "critical" | "warning" | "info";

export type FilterKey =
  | "all"
  | "critical"
  | "warning"
  | "info"
  | "open"
  | "in_progress"
  | "today";

export interface FilterDefinition {
  id: FilterKey;
  label: string;
  count: number;
  tone?: PriorityLevel;
}

export interface TelemetryMetric {
  id: string;
  label: string;
  value: string;
  unit?: string;
  delta?: string;
  tone?: "normal" | "warning" | "critical";
}

export interface ActionQueueRow {
  id: string;
  priority: PriorityLevel;
  asset: string;
  description: string;
  time: string;
  driver: string;
  status: "open" | "in_progress";
  location: string;
  summary: string;
  conciergeStatus: string;
  isToday: boolean;
  metrics: TelemetryMetric[];
}

export interface ActivityEvent {
  id: string;
  asset: string;
  message: string;
  timestamp: string;
  tone: PriorityLevel | "success";
}

export interface FleetHealthData {
  score: number;
  delta: string;
  period: string;
  healthy: number;
  warning: number;
  critical: number;
  total: number;
}

export const FLEET_HEALTH: FleetHealthData = {
  score: 99,
  delta: "+0.4%",
  period: "Today",
  healthy: 296,
  warning: 3,
  critical: 1,
  total: 300,
};

export const ACTION_FILTERS: FilterDefinition[] = [
  { id: "all", label: "All", count: 54 },
  { id: "critical", label: "Critical", count: 1, tone: "critical" },
  { id: "warning", label: "Warning", count: 25, tone: "warning" },
  { id: "info", label: "Info", count: 23, tone: "info" },
  { id: "open", label: "Open", count: 48 },
  { id: "in_progress", label: "In Progress", count: 1 },
  { id: "today", label: "Today", count: 49 },
];

export const ACTION_QUEUE_ROWS: ActionQueueRow[] = [
  {
    id: "inc-0001",
    priority: "critical",
    asset: "SIM-0001",
    description: "Thermal runaway alert · Coolant loop pressure drop",
    time: "2m ago",
    driver: "Mike Ross",
    status: "in_progress",
    location: "M7 Highway, KM 45",
    summary: "Critical telemetry from SIM-0001",
    conciergeStatus: "AI Concierge is active",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "108", unit: "°C", delta: "+21°", tone: "critical" },
      { id: "volt", label: "Voltage", value: "11.6", unit: "V", delta: "-1.2V", tone: "warning" },
      { id: "coolant", label: "Coolant Level", value: "24", unit: "%", delta: "-48%", tone: "critical" },
      { id: "speed", label: "Speed", value: "0", unit: "km/h", delta: "Stopped", tone: "normal" },
    ],
  },
  {
    id: "inc-0042",
    priority: "warning",
    asset: "SIM-0042",
    description: "Battery cell voltage imbalance detected on pack B",
    time: "14m ago",
    driver: "Elena Vance",
    status: "open",
    location: "A4 Ring Road, Exit 12",
    summary: "Cell variance exceeds 45mV threshold",
    conciergeStatus: "AI Concierge monitoring",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "61", unit: "°C", delta: "+6°", tone: "warning" },
      { id: "volt", label: "Voltage", value: "12.1", unit: "V", delta: "-0.4V", tone: "warning" },
      { id: "coolant", label: "Coolant Level", value: "78", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "74", unit: "km/h", delta: "Cruise", tone: "normal" },
    ],
  },
  {
    id: "inc-0118",
    priority: "warning",
    asset: "SIM-0118",
    description: "Front-left brake pad wear threshold reached (15%)",
    time: "28m ago",
    driver: "Daniel Park",
    status: "open",
    location: "North Freight Corridor",
    summary: "Scheduled service recommended within 400 km",
    conciergeStatus: "Advisory dispatched",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "79", unit: "°C", delta: "+9°", tone: "warning" },
      { id: "volt", label: "Voltage", value: "12.8", unit: "V", delta: "Stable", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "86", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "62", unit: "km/h", delta: "Active", tone: "normal" },
    ],
  },
  {
    id: "inc-0087",
    priority: "warning",
    asset: "SIM-0087",
    description: "Rear axle tire pressure low (2.1 bar vs 2.6 bar)",
    time: "41m ago",
    driver: "Sofia Novak",
    status: "open",
    location: "Industrial Bypass, Sector 3",
    summary: "Slow leak pattern across last 3 hours",
    conciergeStatus: "Nearest depot flagged",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "54", unit: "°C", delta: "Nominal", tone: "normal" },
      { id: "volt", label: "Voltage", value: "12.6", unit: "V", delta: "Stable", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "91", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "48", unit: "km/h", delta: "Reduced", tone: "normal" },
    ],
  },
  {
    id: "inc-0204",
    priority: "info",
    asset: "SIM-0204",
    description: "Firmware v4.18.2 staged for overnight installation",
    time: "1h ago",
    driver: "Marcus Chen",
    status: "open",
    location: "West Hub Depot, Bay 9",
    summary: "Vehicle parked and charging at depot",
    conciergeStatus: "Auto-update queued",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "31", unit: "°C", delta: "Idle", tone: "normal" },
      { id: "volt", label: "Voltage", value: "13.2", unit: "V", delta: "Charging", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "95", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "0", unit: "km/h", delta: "Parked", tone: "normal" },
    ],
  },
  {
    id: "inc-0155",
    priority: "info",
    asset: "SIM-0155",
    description: "Geofence arrival confirmed at Central Logistics Yard",
    time: "1h ago",
    driver: "Priya Nair",
    status: "open",
    location: "Central Yard, Gate 2",
    summary: "Route completed 11 min ahead of schedule",
    conciergeStatus: "Idle standby",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "42", unit: "°C", delta: "Cooling", tone: "normal" },
      { id: "volt", label: "Voltage", value: "12.9", unit: "V", delta: "Stable", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "88", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "0", unit: "km/h", delta: "Docked", tone: "normal" },
    ],
  },
  {
    id: "inc-0269",
    priority: "warning",
    asset: "SIM-0269",
    description: "LiDAR lens occlusion detected · Light rain degradation",
    time: "2h ago",
    driver: "Lucas Meyer",
    status: "open",
    location: "M7 Highway, KM 19",
    summary: "Perception fallback active on radar cluster",
    conciergeStatus: "Driver alert acknowledged",
    isToday: true,
    metrics: [
      { id: "temp", label: "Temperature", value: "48", unit: "°C", delta: "Nominal", tone: "normal" },
      { id: "volt", label: "Voltage", value: "12.5", unit: "V", delta: "Stable", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "90", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "58", unit: "km/h", delta: "Cautious", tone: "normal" },
    ],
  },
  {
    id: "inc-0014",
    priority: "info",
    asset: "SIM-0014",
    description: "Scheduled 10,000 km inspection reminder generated",
    time: "3h ago",
    driver: "Hannah Cole",
    status: "open",
    location: "East Terminal, Dock 4",
    summary: "Next available workshop slot tomorrow 08:00",
    conciergeStatus: "Awaiting confirmation",
    isToday: false,
    metrics: [
      { id: "temp", label: "Temperature", value: "36", unit: "°C", delta: "Idle", tone: "normal" },
      { id: "volt", label: "Voltage", value: "12.7", unit: "V", delta: "Stable", tone: "normal" },
      { id: "coolant", label: "Coolant Level", value: "92", unit: "%", delta: "Nominal", tone: "normal" },
      { id: "speed", label: "Speed", value: "0", unit: "km/h", delta: "Parked", tone: "normal" },
    ],
  },
];

export const RECENT_ACTIVITY: ActivityEvent[] = [
  {
    id: "act-1",
    asset: "SIM-0001",
    message: "AI Concierge established voice link with Mike Ross and initiated hazard protocol.",
    timestamp: "11:12:04",
    tone: "critical",
  },
  {
    id: "act-2",
    asset: "SIM-0042",
    message: "Automated diagnostics packet uploaded to regional engineering queue.",
    timestamp: "11:04:19",
    tone: "warning",
  },
  {
    id: "act-3",
    asset: "SIM-0190",
    message: "Tire pressure alert cleared after depot service verification.",
    timestamp: "10:49:52",
    tone: "success",
  },
];
