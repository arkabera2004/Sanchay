/** Wayam AI app mark (gradient tile). Source: public/brand/wayam-mark.svg, shared across the Wayam AI product portfolio. */
export function WayamMark({ size = 32, className = "" }: { size?: number; className?: string }) {
  return (
    <img
      src="/brand/wayam-mark.svg"
      alt="Wayam AI"
      width={size}
      height={size}
      className={`shrink-0 rounded-lg ${className}`}
    />
  );
}
