import type { Route } from "./+types/home";

const appName = "Job Search Engine";
const appDescription = "Buscador de ofertas de empleo.";

export function meta({}: Route.MetaArgs) {
  return [
    { title: appName },
    { name: "description", content: appDescription },
  ];
}

export default function Home() {
  return (
    <main className="container mx-auto p-4 pt-16 text-center text-gray-900 dark:text-gray-100">
      <h1 className="text-3xl font-bold">{appName}</h1>
      <p className="mt-4">{appDescription}</p>
    </main>
  );
}
