import { NextRequest, NextResponse } from 'next/server';
import { Epic, Story, JiraSettings } from '@/lib/types';

interface JiraIssue {
    id: string;
    key: string;
    self: string;
}

interface JiraErrorResponse {
    errorMessages?: string[];
    errors?: Record<string, string>;
}

// Jira Atlassian Document Format (ADF) types
interface ADFTextNode {
    type: 'text';
    text: string;
    marks?: Array<{ type: string }>;
}

interface ADFParagraph {
    type: 'paragraph';
    content: ADFTextNode[];
}

interface ADFListItem {
    type: 'listItem';
    content: ADFParagraph[];
}

interface ADFBulletList {
    type: 'bulletList';
    content: ADFListItem[];
}

type ADFContent = ADFParagraph | ADFBulletList;

// Map app priorities to Jira priorities
function mapPriority(priority: string): string {
    const priorityMap: Record<string, string> = {
        'critical': 'Highest',
        'high': 'High',
        'medium': 'Medium',
        'low': 'Low'
    };
    return priorityMap[priority] || 'Medium';
}

// Create authorization header
function getAuthHeader(email: string, apiToken: string): string {
    const auth = btoa(`${email}:${apiToken}`);
    return `Basic ${auth}`;
}

// Create an epic in Jira
async function createEpic(
    epic: Epic,
    settings: JiraSettings,
    authHeader: string
): Promise<JiraIssue> {
    const url = `${settings.baseUrl}/rest/api/3/issue`;

    const payload = {
        fields: {
            project: {
                key: settings.projectKey
            },
            summary: epic.title,
            description: {
                type: 'doc',
                version: 1,
                content: [
                    {
                        type: 'paragraph',
                        content: [
                            {
                                type: 'text',
                                text: epic.description
                            }
                        ]
                    }
                ]
            },
            issuetype: {
                name: 'Epic'
            },
            priority: {
                name: mapPriority(epic.priority)
            },
            labels: epic.labels
        }
    };

    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Authorization': authHeader,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        body: JSON.stringify(payload)
    });

    if (!response.ok) {
        const error: JiraErrorResponse = await response.json();
        throw new Error(
            error.errorMessages?.join(', ') ||
            Object.values(error.errors || {}).join(', ') ||
            `Failed to create epic: ${response.statusText}`
        );
    }

    return await response.json();
}

// Create a story in Jira and link it to an epic
async function createStory(
    story: Story,
    epicKey: string,
    settings: JiraSettings,
    authHeader: string
): Promise<JiraIssue> {
    const url = `${settings.baseUrl}/rest/api/3/issue`;

    // Build description with acceptance criteria
    const descriptionContent: ADFContent[] = [
        {
            type: 'paragraph',
            content: [
                {
                    type: 'text',
                    text: story.description
                }
            ]
        }
    ];

    // Add acceptance criteria if present
    if (story.acceptanceCriteria && story.acceptanceCriteria.length > 0) {
        descriptionContent.push({
            type: 'paragraph',
            content: [
                {
                    type: 'text',
                    text: '\n\nAcceptance Criteria:',
                    marks: [{ type: 'strong' }]
                }
            ]
        });

        descriptionContent.push({
            type: 'bulletList',
            content: story.acceptanceCriteria.map(criteria => ({
                type: 'listItem',
                content: [
                    {
                        type: 'paragraph',
                        content: [
                            {
                                type: 'text',
                                text: criteria
                            }
                        ]
                    }
                ]
            }))
        });
    }

    const payload = {
        fields: {
            project: {
                key: settings.projectKey
            },
            summary: story.title,
            description: {
                type: 'doc',
                version: 1,
                content: descriptionContent
            },
            issuetype: {
                name: 'Story'
            },
            priority: {
                name: mapPriority(story.priority)
            },
            parent: {
                key: epicKey
            }
        }
    };

    // Add story points if the field exists (this is a common custom field)
    // Note: Story points field ID varies by Jira instance
    // Users may need to customize this
    if (story.storyPoints) {
        (payload.fields as any).customfield_10395 = story.storyPoints;
    }

    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Authorization': authHeader,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        body: JSON.stringify(payload)
    });

    if (!response.ok) {
        const error: JiraErrorResponse = await response.json();
        throw new Error(
            error.errorMessages?.join(', ') ||
            Object.values(error.errors || {}).join(', ') ||
            `Failed to create story: ${response.statusText}`
        );
    }

    return await response.json();
}

export async function POST(request: NextRequest) {
    try {
        const body = await request.json();
        const { epics }: { epics: Epic[] } = body;

        // Read settings from environment variables
        const settings: JiraSettings = {
            baseUrl: process.env.NEXT_PUBLIC_JIRA_BASE_URL || '',
            projectKey: process.env.NEXT_PUBLIC_JIRA_PROJECT_KEY || '',
            apiToken: process.env.JIRA_API_TOKEN || '',
            userEmail: process.env.JIRA_USER_EMAIL || '',
        };

        // Validate settings
        if (!settings.baseUrl || !settings.projectKey || !settings.apiToken || !settings.userEmail) {
            return NextResponse.json(
                {
                    success: false,
                    createdEpics: 0,
                    createdStories: 0,
                    error: 'Missing required Jira environment variables. Please check your .env.local file.'
                },
                { status: 400 }
            );
        }

        // Validate epics
        if (!epics || !Array.isArray(epics) || epics.length === 0) {
            return NextResponse.json(
                {
                    success: false,
                    createdEpics: 0,
                    createdStories: 0,
                    error: 'No epics provided'
                },
                { status: 400 }
            );
        }

        const authHeader = getAuthHeader(settings.userEmail, settings.apiToken);

        let createdEpicsCount = 0;
        let createdStoriesCount = 0;
        const errors: string[] = [];

        // Create epics and their stories
        for (const epic of epics) {
            try {
                // Create the epic
                const createdEpic = await createEpic(epic, settings, authHeader);
                createdEpicsCount++;

                // Create stories for this epic
                if (epic.stories && epic.stories.length > 0) {
                    for (const story of epic.stories) {
                        try {
                            await createStory(story, createdEpic.key, settings, authHeader);
                            createdStoriesCount++;
                        } catch (storyError) {
                            const errorMsg = storyError instanceof Error ? storyError.message : 'Unknown error';
                            errors.push(`Failed to create story "${story.title}": ${errorMsg}`);
                            console.error(`Error creating story ${story.title}:`, storyError);
                        }
                    }
                }
            } catch (epicError) {
                const errorMsg = epicError instanceof Error ? epicError.message : 'Unknown error';
                errors.push(`Failed to create epic "${epic.title}": ${errorMsg}`);
                console.error(`Error creating epic ${epic.title}:`, epicError);
            }
        }

        // Determine success based on whether we created anything
        const success = createdEpicsCount > 0;
        const responseData = {
            success,
            createdEpics: createdEpicsCount,
            createdStories: createdStoriesCount,
            error: errors.length > 0 ? errors.join('; ') : undefined
        };

        return NextResponse.json(responseData, { status: success ? 200 : 500 });

    } catch (error) {
        console.error('Error in Jira API route:', error);
        const errorMsg = error instanceof Error ? error.message : 'Unknown error occurred';

        return NextResponse.json(
            {
                success: false,
                createdEpics: 0,
                createdStories: 0,
                error: errorMsg
            },
            { status: 500 }
        );
    }
}
