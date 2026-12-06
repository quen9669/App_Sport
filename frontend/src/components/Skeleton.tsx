// Shimmer skeleton placeholder for lazy-loaded pages while keeping screen-reader text.
export default function PageSkeleton() {
  return (
    <div className="skeleton-stack" aria-busy="true">
      <span className="visually-hidden">Chargement…</span>
      <div className="skeleton skeleton--title" aria-hidden="true" />
      <div className="skeleton skeleton--tall" aria-hidden="true" />
      <div className="skeleton" aria-hidden="true" />
    </div>
  )
}
