export type Skill = "qa" | "writer" | "artifact";
export type LLMProvider = "cloud" | "local";
export type ArtifactType = "markdown" | "html" | null;

export interface SessionSummary {
  id: string;
  title: string;
  llm_provider: LLMProvider;
  llm_model: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  skill: Skill | null;
  artifact_type: ArtifactType;
  artifact_content: string | null;
}

export interface ChatResponse {
  message_id: string;
  skill: Skill;
  reply: string;
  artifact_type: ArtifactType;
  artifact_content: string | null;
  llm_provider: LLMProvider;
  llm_model: string;
  sources: string[];
}

export interface GlobalConfig {
  llm_provider: LLMProvider;
  anthropic_model: string;
  ollama_model: string;
  ollama_host: string;
  has_anthropic_key: boolean;
}
