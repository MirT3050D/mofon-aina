export type AgeTier = 'KID' | 'TEEN' | 'ADULT';
export type PastorPersona = 'BRO' | 'SHEPHERD' | 'COACH';
export type PreferredLanguage = 'mg' | 'fr' | 'en';
export type ReminderLevel = 1 | 2 | 3;
export type SessionStatus = 'IN_PROGRESS' | 'COMPLETED';

export interface UserPreferences {
  pastor_persona: PastorPersona;
  custom_pastor_style: string;
  preferred_language: PreferredLanguage;
  reminder_time: string;
  reminder_level: ReminderLevel;
  streak_count: number;
  grace_days_available: number;
  last_completed_date: string | null;
  onboarding_completed: boolean;
}

export interface UserProfile {
  id: string;
  username: string;
  first_name: string;
  masked_email: string;
  birth_date: string | null;
  age_tier: AgeTier;
  preferences: UserPreferences;
}

export interface DailyMana {
  id: string;
  date: string;
  reference: string;
  verse_text: string;
  mana_explanation: string;
  display_explanation?: string;
  is_adapted?: boolean;
  adapted_for_tier?: AgeTier;
  source_url: string;
  created_at: string;
}

export interface SummaryCardData {
  title: string;
  core_lesson: string;
  action_step: string;
  prayer: string;
}

export interface ChatMessage {
  id: string;
  session: string;
  role: 'user' | 'model';
  content: string;
  created_at: string;
  synced?: boolean;
}

export interface MeditationSession {
  id: string;
  mana: DailyMana;
  status: SessionStatus;
  summary_card: SummaryCardData | null;
  started_at: string;
  completed_at: string | null;
  messages: ChatMessage[];
}

export interface StreakUpdate {
  streak_count: number;
  grace_days_available: number;
  used_grace_day: boolean;
  earned_grace_day: boolean;
}

export interface VerseGameProgressEntry {
  id: string;
  mana: string;
  reference: string;
  level: 1 | 2 | 3;
  score: number;
  completed_at: string;
}
