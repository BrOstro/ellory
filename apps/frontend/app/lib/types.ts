export type ProjectSummary = {
  id: number;
  thread_id: string;
  idea: string;
  status: string;
  created_at: string;
};

export type DecisionItem = {
  type: "decision";
  id: number;
  question: string;
  participants: string[] | null;
  options_considered: string[] | null;
  tradeoffs: string[] | null;
  final_decision: string | null;
  reasoning: string | null;
  follow_ups: string[] | null;
  timestamp: string;
};

export type ArchitectureItem = {
  type: "architecture";
  id: number;
  overview: string | null;
  tech_stack: string[] | Record<string, string> | null;
  components: Record<string, unknown>[] | null;
  data_model_summary: string | null;
  scalability_notes: string | null;
  timestamp: string;
};

export type CriticReviewItem = {
  type: "critic_review";
  id: number;
  approved: boolean;
  issues: string[] | null;
  suggestions: string[] | null;
  overall_score: number | null;
  timestamp: string;
};

export type FullStackStrategyItem = {
  type: "full_stack_strategy";
  id: number;
  frontend: string | null;
  backend: string | null;
  database: string | null;
  reasoning: string | null;
  key_advantages: string[] | null;
  potential_drawbacks: string[] | null;
  recommended_for_this_project: string | null;
  timestamp: string;
};

export type TimelineItem = DecisionItem | ArchitectureItem | CriticReviewItem | FullStackStrategyItem;

export type ProjectDetail = {
  id: number;
  thread_id: string;
  idea: string;
  refined_idea: string | null;
  target_audience: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  timeline: TimelineItem[];
};
