"use client";

import { useQuery } from "@tanstack/react-query";

type FeedbackStats = {
  total: number;
  accepted: number;
  rejected: number;
  acceptance_rate: number;
};

type FeedbackItem = {
  id: number;
  pull_request_id: number;
  category: string;
  target_identifier?: string;
  accepted: boolean;
  comment?: string;
  created_at: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function FeedbackPage() {
  const { data: stats } = useQuery<FeedbackStats, Error>({
    queryKey: ["feedbackStats"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/api/feedback/stats`);
      if (!res.ok) throw new Error("Failed to fetch feedback stats");
      return res.json();
    },
    initialData: {
      total: 0,
      accepted: 0,
      rejected: 0,
      acceptance_rate: 0,
    }
  });

  const { data: history } = useQuery<FeedbackItem[], Error>({
    queryKey: ["feedbackHistory"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/api/feedback`);
      if (!res.ok) throw new Error("Failed to fetch feedback history");
      return res.json();
    },
    initialData: []
  });

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-6">AI Suggestion Feedback</h1>
      
      <div className="grid grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
          <div className="text-sm font-medium text-gray-500 mb-1">Total Suggestions</div>
          <div className="text-3xl font-bold text-gray-900">{stats.total}</div>
        </div>
        <div className="bg-white rounded-xl border border-green-200 p-6 shadow-sm">
          <div className="text-sm font-medium text-green-600 mb-1">Accepted (True Positives)</div>
          <div className="text-3xl font-bold text-gray-900">{stats.accepted}</div>
        </div>
        <div className="bg-white rounded-xl border border-red-200 p-6 shadow-sm">
          <div className="text-sm font-medium text-red-600 mb-1">Rejected (False Positives)</div>
          <div className="text-3xl font-bold text-gray-900">{stats.rejected}</div>
        </div>
        <div className="bg-white rounded-xl border border-blue-200 p-6 shadow-sm">
          <div className="text-sm font-medium text-blue-600 mb-1">Acceptance Rate</div>
          <div className="text-3xl font-bold text-gray-900">{(stats.acceptance_rate * 100).toFixed(1)}%</div>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
          <h2 className="text-lg font-semibold text-gray-900">Recent Feedback History</h2>
        </div>
        <table className="w-full text-left text-sm text-gray-500">
          <thead className="bg-gray-50 text-gray-700 uppercase">
            <tr>
              <th className="px-6 py-3 border-b">PR ID</th>
              <th className="px-6 py-3 border-b">Category</th>
              <th className="px-6 py-3 border-b">Status</th>
              <th className="px-6 py-3 border-b">Comment</th>
            </tr>
          </thead>
          <tbody>
            {history.length === 0 ? (
              <tr>
                <td colSpan={4} className="px-6 py-8 text-center text-gray-500">
                  No feedback recorded yet.
                </td>
              </tr>
            ) : (
              history.map((item) => (
                <tr key={item.id} className="border-b">
                  <td className="px-6 py-4 font-medium text-gray-900">#{item.pull_request_id}</td>
                  <td className="px-6 py-4">{item.category}{item.target_identifier ? `: ${item.target_identifier}` : ""}</td>
                  <td className={`px-6 py-4 font-medium ${item.accepted ? 'text-green-600' : 'text-red-600'}`}>
                    {item.accepted ? 'Accepted' : 'Rejected'}
                  </td>
                  <td className="px-6 py-4">{item.comment ? `"${item.comment}"` : "-"}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
