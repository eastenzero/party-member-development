export interface ReportDefinition {
  id: string;
  name: string;
  type: "ledger" | "supervision" | "college" | "risk";
  description: string;
  owner: string;
  updateFrequency: string;
  recommendedScope: string;
}
