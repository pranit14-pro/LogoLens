export const LogoMark = ({ size = 32, className = "" }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" className={className} aria-hidden="true">
    <rect width="64" height="64" rx="16" fill="#0F172A" />
    <circle cx="25" cy="27" r="13" fill="none" stroke="#14B8A6" strokeWidth="5" />
    <circle cx="39" cy="27" r="13" fill="none" stroke="#4338CA" strokeWidth="5" />
    <circle cx="32" cy="39" r="13" fill="none" stroke="#F97316" strokeWidth="5" />
    <circle cx="32" cy="31" r="3.5" fill="#F8FAFC" />
  </svg>
);
