import { Link } from "react-router-dom";
import { AppHeader } from "@/components/AppHeader";
import { Button } from "@/components/ui/button";

const NotFound = () => (
  <div className="min-h-screen bg-gradient-to-br from-primary-light via-background to-accent-light">
    <AppHeader />
    <main className="container mx-auto max-w-md px-4 py-24 text-center">
      <h1 className="text-3xl font-bold text-foreground">Sayfa bulunamadı</h1>
      <p className="mt-3 text-muted-foreground">Aradığınız adres yok veya taşınmış olabilir.</p>
      <Button asChild className="mt-8">
        <Link to="/">Ana sayfaya dön</Link>
      </Button>
    </main>
  </div>
);

export default NotFound;
