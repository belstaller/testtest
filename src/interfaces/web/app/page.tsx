import Link from "next/link";

export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-8">
      <div className="max-w-2xl w-full text-center space-y-8">
        {/* Header */}
        <div className="space-y-4">
          <h1 className="text-4xl font-bold tracking-tight">
            anthropic test
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-400">
            Production-ready full-stack application built with{" "}
            <span className="font-semibold">Next.js</span>,{" "}
            <span className="font-semibold">FastAPI</span>, and{" "}
            <span className="font-semibold">PostgreSQL</span>.
          </p>
        </div>

        {/* Tech stack badges */}
        <div className="flex flex-wrap justify-center gap-3">
          {["Next.js 14", "FastAPI", "PostgreSQL", "Docker", "Clean Architecture"].map(
            (tech) => (
              <span
                key={tech}
                className="px-3 py-1 text-sm font-medium bg-gray-100 dark:bg-gray-800 rounded-full"
              >
                {tech}
              </span>
            ),
          )}
        </div>

        {/* Navigation cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-8">
          <Link
            href="/users"
            className="group p-6 border rounded-xl hover:border-blue-500 transition-colors"
          >
            <h2 className="text-xl font-semibold mb-2 group-hover:text-blue-500">
              Users →
            </h2>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              Browse, create, and manage users via the REST API.
            </p>
          </Link>

          <a
            href={`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/docs`}
            target="_blank"
            rel="noopener noreferrer"
            className="group p-6 border rounded-xl hover:border-blue-500 transition-colors"
          >
            <h2 className="text-xl font-semibold mb-2 group-hover:text-blue-500">
              API Docs →
            </h2>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              Interactive Swagger UI for the FastAPI backend.
            </p>
          </a>
        </div>

        {/* Architecture note */}
        <div className="mt-8 p-4 border-l-4 border-blue-500 text-left bg-blue-50 dark:bg-blue-950 rounded-r-lg">
          <p className="text-sm text-blue-800 dark:text-blue-200">
            <strong>Clean Architecture</strong> — all source code is organised
            into <code>domain/</code>, <code>application/</code>,{" "}
            <code>infrastructure/</code>, and <code>interfaces/</code> layers.
            Dependencies only point inward.
          </p>
        </div>
      </div>
    </main>
  );
}
