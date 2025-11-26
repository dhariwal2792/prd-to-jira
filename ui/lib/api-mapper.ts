import { Epic, Story, GenerateResponse, Priority, StoryPoints } from './types';

// Server response interfaces
interface ServerStory {
  title: string;
  description: string;
  type: string;
  priority: string;
  story_points: number;
  labels: string[];
  acceptance_criteria: string[];
}

interface ServerEpic {
  title: string;
  description: string;
  priority: string;
  labels: string[];
  stories: ServerStory[];
}

interface ServerResponse {
  success: boolean;
  session_id: string;
  data: {
    project_name: string;
    prd_content: string;
    metadata: {
      epic_count: number;
      generated_at: string;
      story_count: number;
      version: string;
    };
    epics: ServerEpic[];
  };
}

// Session storage key
const SESSION_ID_KEY = 'prd_session_id';

/**
 * Store session ID in localStorage
 */
export function storeSessionId(sessionId: string): void {
  if (typeof window !== 'undefined') {
    localStorage.setItem(SESSION_ID_KEY, sessionId);
  }
}

/**
 * Retrieve session ID from localStorage
 */
export function getSessionId(): string | null {
  if (typeof window !== 'undefined') {
    return localStorage.getItem(SESSION_ID_KEY);
  }
  return null;
}

/**
 * Clear session ID from localStorage
 */
export function clearSessionId(): void {
  if (typeof window !== 'undefined') {
    localStorage.removeItem(SESSION_ID_KEY);
  }
}

/**
 * Normalize priority from server format (High/Medium/Low) to app format (high/medium/low)
 */
function normalizePriority(serverPriority: string): Priority {
  const normalized = serverPriority.toLowerCase();
  if (normalized === 'high' || normalized === 'medium' || normalized === 'low' || normalized === 'critical') {
    return normalized as Priority;
  }
  return 'medium'; // default fallback
}

/**
 * Normalize story points to valid values
 */
function normalizeStoryPoints(points: number): StoryPoints {
  const validPoints: StoryPoints[] = [1, 2, 3, 5, 8, 13, 21];
  if (validPoints.includes(points as StoryPoints)) {
    return points as StoryPoints;
  }
  // Find closest valid story point
  return validPoints.reduce((prev, curr) =>
    Math.abs(curr - points) < Math.abs(prev - points) ? curr : prev
  );
}

/**
 * Map server story to app story format
 */
function mapStory(serverStory: ServerStory, epicId: string, order: number): Story {
  return {
    id: crypto.randomUUID(),
    epicId,
    title: serverStory.title,
    description: serverStory.description,
    acceptanceCriteria: serverStory.acceptance_criteria,
    storyPoints: normalizeStoryPoints(serverStory.story_points),
    priority: normalizePriority(serverStory.priority),
    order
  };
}

/**
 * Map server epic to app epic format
 */
function mapEpic(serverEpic: ServerEpic, order: number): Epic {
  const epicId = crypto.randomUUID();

  return {
    id: epicId,
    title: serverEpic.title,
    description: serverEpic.description,
    priority: normalizePriority(serverEpic.priority),
    labels: serverEpic.labels,
    order,
    stories: serverEpic.stories.map((story, index) => mapStory(story, epicId, index))
  };
}

/**
 * Transform server response to match the GenerateResponse interface
 */
export function mapServerResponse(serverResponse: ServerResponse): GenerateResponse {
  // Store session ID
  if (serverResponse.session_id) {
    storeSessionId(serverResponse.session_id);
  }

  // Map epics and stories
  const epics = serverResponse.data.epics.map((epic, index) => mapEpic(epic, index));

  return {
    success: serverResponse.success,
    epics
  };
}

/**
 * Export server response type for use in API calls
 */
export type { ServerResponse };
