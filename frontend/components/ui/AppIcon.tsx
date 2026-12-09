import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { icons, iconSizes, type IconName, type IconSize } from "@/lib/icons";

export interface AppIconProps {
  name: IconName;
  size?: IconSize;
  className?: string;
  "aria-label"?: string;
}

export function AppIcon({ name, size = "md", className, "aria-label": ariaLabel }: AppIconProps) {
  const px = iconSizes[size];
  return (
    <FontAwesomeIcon
      icon={icons[name]}
      width={px}
      height={px}
      className={`inline-flex shrink-0 items-center justify-center ${className ?? ""}`}
      aria-hidden={ariaLabel ? undefined : true}
      aria-label={ariaLabel}
    />
  );
}
