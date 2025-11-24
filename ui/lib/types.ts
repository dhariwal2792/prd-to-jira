export interface Epic {
  id: string;
  title: string;
  description: string;
  priority: Priority;
  labels: string[];
  stories: Story[];
  order: number;
}

export interface Story {
  id: string;
  epicId: string;
  title: string;
  description: string;
  acceptanceCriteria: string[];
  storyPoints: StoryPoints;
  priority: Priority;
  order: number;
}

export type Priority = 'low' | 'medium' | 'high' | 'critical';
export type StoryPoints = 1 | 2 | 3 | 5 | 8 | 13 | 21;

export interface JiraSettings {
  baseUrl: string;
  projectKey: string;
  apiToken: string;
  userEmail: string;
}

export interface GenerateResponse {
  success: boolean;
  epics: Epic[];
  error?: string;
}

export interface CreateJiraResponse {
  success: boolean;
  createdEpics: number;
  createdStories: number;
  error?: string;
}
