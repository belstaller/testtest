import Link from "next/link";
import { UserListResponse } from "@/types/user";

async function getUsers(): Promise<UserListResponse> {
  const apiUrl =
    process.env.INTERNAL_API_URL ?? process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

  const res = await fetch(`${apiUrl}/api/users?limit=50&offset=0`, {
    // Revalidate every 60 seconds (ISR)
    next: { revalidate: 60 },
  });

  if (!res.ok) {
    throw new Error(`Failed to fetch users: ${res.statusText}`);
  }

  return res.json();
}

export default async function UsersPage() {
  let data: UserListResponse | null = null;
  let error: string | null = null;

  try {
    data = await getUsers();
  } catch (err) {
    error = err instanceof Error ? err.message : "Unknown error";
  }

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link href="/" className="text-sm text-gray-500 hover:underline mb-2 block">
              ← Home
            </Link>
            <h1 className="text-3xl font-bold">Users</h1>
            {data && (
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                {data.total} user{data.total !== 1 ? "s" : ""} registered
              </p>
            )}
          </div>
          <Link
            href="/users/new"
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            + New User
          </Link>
        </div>

        {/* Error state */}
        {error && (
          <div className="p-4 bg-red-50 dark:bg-red-950 border border-red-200 dark:border-red-800 rounded-lg">
            <p className="text-red-700 dark:text-red-300">
              <strong>Error:</strong> {error}
            </p>
            <p className="text-sm text-red-600 dark:text-red-400 mt-1">
              Make sure the backend API is running at{" "}
              <code>{process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}</code>.
            </p>
          </div>
        )}

        {/* User table */}
        {data && data.items.length === 0 && (
          <div className="text-center py-16 text-gray-500">
            <p className="text-lg">No users yet.</p>
            <Link href="/users/new" className="text-blue-500 hover:underline mt-2 block">
              Create the first user →
            </Link>
          </div>
        )}

        {data && data.items.length > 0 && (
          <div className="overflow-x-auto rounded-xl border">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-900">
                <tr>
                  {["Name", "Email", "Role", "Status", "Created"].map((h) => (
                    <th
                      key={h}
                      className="px-4 py-3 text-left font-semibold text-gray-600 dark:text-gray-400"
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y">
                {data.items.map((user) => (
                  <tr
                    key={user.id}
                    className="hover:bg-gray-50 dark:hover:bg-gray-900 transition-colors"
                  >
                    <td className="px-4 py-3 font-medium">{user.full_name}</td>
                    <td className="px-4 py-3 text-gray-600 dark:text-gray-400">
                      {user.email}
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                          user.role === "admin"
                            ? "bg-purple-100 text-purple-700 dark:bg-purple-900 dark:text-purple-300"
                            : user.role === "member"
                              ? "bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300"
                              : "bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300"
                        }`}
                      >
                        {user.role}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                          user.is_active
                            ? "bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300"
                            : "bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300"
                        }`}
                      >
                        {user.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-gray-500">
                      {new Date(user.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </main>
  );
}
