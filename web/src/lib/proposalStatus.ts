// sanchay_proposal.status is literally the decision string decide_proposal()
// was called with - "pending" | "approve" | "change" | "reject" - never the
// past-tense "approved"/"rejected" a screen would show a stores officer.
export function proposalStatusLabel(status: string): string {
  if (status === "approve") return "Approved";
  if (status === "change") return "Approved (changed)";
  if (status === "reject") return "Rejected";
  if (status === "pending") return "Waiting for you";
  return status;
}

export function proposalStatusTone(status: string): "amber" | "pass" | "fail" | "neutral" {
  if (status === "approve" || status === "change") return "pass";
  if (status === "reject") return "fail";
  if (status === "pending") return "amber";
  return "neutral";
}
