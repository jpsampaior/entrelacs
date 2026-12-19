import Image from "next/image"

// The official mark and wordmark from entrelacs.ai, for dark (navy) surfaces.
export function Logo({ className }: { className?: string }) {
  return (
    <Image
      src="/brand/logo-on-dark.svg"
      alt="Entrelacs"
      width={876}
      height={230}
      priority
      className={className}
    />
  )
}
