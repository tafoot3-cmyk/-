import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { redirect } from "next/navigation";

async function logout() {
  "use server";
  const supabase = createClient();
  await supabase.auth.signOut();
  redirect("/login");
}

export default function NavBar() {
  return (
    <header className="sticky top-0 z-10 flex items-center justify-between border-b border-gray-200 bg-white/80 px-4 py-3 backdrop-blur dark:border-gray-800 dark:bg-gray-950/80">
      <nav className="flex gap-4 text-sm font-medium">
        <Link href="/">ダッシュボード</Link>
        <Link href="/esop">持ち株会</Link>
      </nav>
      <form action={logout}>
        <button type="submit" className="text-sm text-gray-500 dark:text-gray-400">
          ログアウト
        </button>
      </form>
    </header>
  );
}
