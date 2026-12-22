import { Link } from "react-router-dom";

/** Shared top bar: the logo always leads home, pages add their own context. */
export const AppHeader = ({ children }: { children?: React.ReactNode }) => (
  <header className="sticky top-0 z-50 border-b border-border bg-background/90 backdrop-blur-sm">
    <div className="container mx-auto flex h-16 items-center justify-between gap-4 px-4">
      <Link to="/" className="rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
        <img src="/medvice.png" alt="Medvice ana sayfa" className="h-9 w-auto" />
      </Link>
      {children}
    </div>
  </header>
);
