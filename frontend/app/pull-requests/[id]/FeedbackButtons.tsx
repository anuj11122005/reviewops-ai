"use client";

import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";

interface FeedbackButtonsProps {
  pullRequestId: number;
  category: string;
  targetIdentifier?: string;
  apiBase: string;
}

export default function FeedbackButtons({
  pullRequestId,
  category,
  targetIdentifier,
  apiBase,
}: FeedbackButtonsProps) {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [status, setStatus] = useState<"accepted" | "rejected" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const queryClient = useQueryClient();

  const handleFeedback = async (accepted: boolean) => {
    setIsSubmitting(true);
    setError(null);
    
    try {
      const res = await fetch(`${apiBase}/api/feedback/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pull_request_id: pullRequestId,
          category,
          target_identifier: targetIdentifier,
          accepted,
        }),
      });

      if (!res.ok) {
        if (res.status === 409) {
            // Fetch the actual stored status from the response detail
            const errorData = await res.json();
            const existingAccepted = errorData.detail?.accepted;
            setStatus(existingAccepted === true ? "accepted" : "rejected");
            return;
        }
        throw new Error(`HTTP ${res.status}`);
      }
      
      setStatus(accepted ? "accepted" : "rejected");
      queryClient.invalidateQueries({ queryKey: ["feedbackHistory"] });
      queryClient.invalidateQueries({ queryKey: ["feedbackStats"] });
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to submit");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (status === "accepted") {
    return <span className="text-xs font-medium text-green-600 px-2 py-1">✓ Accepted</span>;
  }
  
  if (status === "rejected") {
    return <span className="text-xs font-medium text-red-600 px-2 py-1">✗ Rejected</span>;
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="flex gap-2">
        <button
          className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded hover:bg-green-200 disabled:opacity-50"
          onClick={() => handleFeedback(true)}
          disabled={isSubmitting}
        >
          {isSubmitting ? "..." : "Accept"}
        </button>
        <button
          className="text-xs bg-red-100 text-red-700 px-2 py-1 rounded hover:bg-red-200 disabled:opacity-50"
          onClick={() => handleFeedback(false)}
          disabled={isSubmitting}
        >
          {isSubmitting ? "..." : "Reject"}
        </button>
      </div>
      {error && <span className="text-[10px] text-red-500">{error}</span>}
    </div>
  );
}
