import { Epic, GenerateResponse, CreateJiraResponse, JiraSettings } from './types';

export async function generateEpicsFromPRD(file: File): Promise<GenerateResponse> {
  await new Promise(resolve => setTimeout(resolve, 2500));

  return {
    success: true,
    epics: [
      {
        id: crypto.randomUUID(),
        title: 'User Authentication System',
        description: 'Implement complete user authentication including login, registration, password recovery, and session management.',
        priority: 'high',
        labels: ['auth', 'security', 'mvp'],
        order: 0,
        stories: [
          {
            id: crypto.randomUUID(),
            epicId: '',
            title: 'Create login page UI',
            description: 'Design and implement a responsive login page with email and password fields.',
            acceptanceCriteria: [
              'Email input with validation',
              'Password input with show/hide toggle',
              'Remember me checkbox',
              'Forgot password link',
              'Submit button with loading state'
            ],
            storyPoints: 3,
            priority: 'high',
            order: 0
          },
          {
            id: crypto.randomUUID(),
            epicId: '',
            title: 'Implement login API integration',
            description: 'Connect login form to authentication API and handle responses.',
            acceptanceCriteria: [
              'Call auth API on form submit',
              'Handle success - store token and redirect',
              'Handle errors - display messages',
              'Implement rate limiting feedback'
            ],
            storyPoints: 5,
            priority: 'high',
            order: 1
          }
        ]
      },
      {
        id: crypto.randomUUID(),
        title: 'Dashboard & Analytics',
        description: 'Build the main dashboard with key metrics and data visualization.',
        priority: 'medium',
        labels: ['dashboard', 'analytics'],
        order: 1,
        stories: [
          {
            id: crypto.randomUUID(),
            epicId: '',
            title: 'Dashboard layout and navigation',
            description: 'Create responsive sidebar navigation and main content area.',
            acceptanceCriteria: [
              'Responsive sidebar',
              'Header with profile menu',
              'Mobile hamburger menu'
            ],
            storyPoints: 5,
            priority: 'high',
            order: 0
          }
        ]
      },
      {
        id: crypto.randomUUID(),
        title: 'Settings & Preferences',
        description: 'User settings for account management and preferences.',
        priority: 'low',
        labels: ['settings'],
        order: 2,
        stories: [
          {
            id: crypto.randomUUID(),
            epicId: '',
            title: 'Profile settings page',
            description: 'Allow users to update their profile information.',
            acceptanceCriteria: [
              'Edit name and email',
              'Upload profile picture',
              'Change password section'
            ],
            storyPoints: 3,
            priority: 'low',
            order: 0
          }
        ]
      }
    ]
  };
}

export async function createInJira(epics: Epic[]): Promise<CreateJiraResponse> {
  try {
    const response = await fetch('/api/jira/create', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ epics }),
    });

    const data: CreateJiraResponse = await response.json();

    if (!response.ok) {
      return {
        success: false,
        createdEpics: data.createdEpics || 0,
        createdStories: data.createdStories || 0,
        error: data.error || `HTTP ${response.status}: ${response.statusText}`,
      };
    }

    return data;
  } catch (error) {
    console.error('Error calling Jira API:', error);
    return {
      success: false,
      createdEpics: 0,
      createdStories: 0,
      error: error instanceof Error ? error.message : 'Network error occurred',
    };
  }
}
