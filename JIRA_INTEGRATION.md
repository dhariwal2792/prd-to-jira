# Jira Integration Documentation

## Overview

This implementation integrates the Atlassian Jira REST API v3 to create epics and stories directly from your generated JSON array. When you click the "Push to Jira" button, the application will:

1. Create epics in your Jira project
2. Create stories under each epic with proper parent-child linking
3. Set priorities, labels, descriptions, and acceptance criteria
4. Handle errors gracefully and report results

## Setup Instructions

### 1. Generate a Jira API Token

1. Log in to your Atlassian account at https://id.atlassian.com
2. Go to **Security** → **API tokens**
3. Click **Create API token**
4. Give it a name (e.g., "PRD to Jira Integration")
5. Copy the generated token (you won't be able to see it again!)

### 2. Configure Settings in the Application

1. Click the **Settings** icon in the application header
2. Fill in the following fields:
   - **Jira Base URL**: Your Jira instance URL (e.g., `https://yourcompany.atlassian.net`)
   - **Project Key**: The key of your Jira project (e.g., `PROJ`)
   - **API Token**: The token you generated in step 1
   - **User Email**: Your Atlassian account email

3. Click **Save Settings**

### 3. Using the Integration

1. Upload a PRD document and generate epics and stories
2. Review and edit the generated epics/stories as needed
3. Click **Push to Jira** button in the bottom bar
4. Wait for the process to complete
5. Check your Jira project to see the created issues

## Technical Details

### API Endpoint

**POST** `/api/jira/create`

**Request Body:**
```json
{
  "epics": [...],
  "settings": {
    "baseUrl": "https://yourcompany.atlassian.net",
    "projectKey": "PROJ",
    "apiToken": "your-api-token",
    "userEmail": "your-email@example.com"
  }
}
```

**Response:**
```json
{
  "success": true,
  "createdEpics": 3,
  "createdStories": 8,
  "error": "Optional error message if partial failure"
}
```

### Priority Mapping

Application priorities are mapped to Jira priorities as follows:

| App Priority | Jira Priority |
|--------------|---------------|
| critical     | Highest       |
| high         | High          |
| medium       | Medium        |
| low          | Low           |

### Story Points

Story points are set using the custom field `customfield_10016`, which is the default for many Jira instances. If your instance uses a different field ID:

1. Find your story points field ID in Jira
2. Update line 198 in `/ui/app/api/jira/create/route.ts`

### Epic-Story Linking

Stories are linked to epics using the `parent` field, which is the standard approach for Jira Cloud. If you're using Jira Server/Data Center and this doesn't work, you may need to use the epic link custom field instead.

### Description Format

Descriptions use Jira's Atlassian Document Format (ADF). The implementation includes:
- Epic/Story description text
- Acceptance criteria as a bulleted list (for stories)
- Proper formatting with paragraphs and lists

## Troubleshooting

### "Invalid settings" error
- Verify all settings fields are filled in
- Check that your base URL doesn't have a trailing slash
- Ensure your API token is correct

### "Failed to create epic/story" errors
- Verify your project key is correct
- Check that "Epic" and "Story" issue types exist in your project
- Ensure you have permission to create issues in the project
- Check Jira's issue type configuration

### Story points not appearing
- Your Jira instance may use a different custom field ID
- Find the correct field ID and update the code (see "Story Points" section above)

### Authentication errors
- Verify your email and API token are correct
- Check that your API token hasn't expired
- Ensure you have the necessary permissions in Jira

## Security Notes

- API tokens are stored in browser localStorage
- Tokens are sent to the Next.js API route (server-side)
- The server makes requests to Jira on your behalf
- Always use HTTPS in production
- Consider implementing additional security measures for production use

## Customization

### Custom Fields

To add custom fields to epics or stories, modify the `payload.fields` object in the `createEpic` or `createStory` functions in `/ui/app/api/jira/create/route.ts`.

Example:
```typescript
payload.fields = {
  ...payload.fields,
  customfield_12345: "Custom value"
};
```

### Different Issue Types

If your project uses different issue type names (e.g., "Feature" instead of "Epic"), update the `issuetype.name` values in the payload objects.

## Files Modified

- **[NEW]** `/ui/app/api/jira/create/route.ts` - Backend API route for Jira integration
- **[MODIFIED]** `/ui/lib/mock-api.ts` - Updated `createInJira` to call real API
