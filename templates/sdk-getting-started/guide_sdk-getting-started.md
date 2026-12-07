# SDK getting started guide

> Thank you for downloading this template from The Good Docs Project! Before using the template, read this template guide for information about how to complete each section. Want to explore more templates? Check them out in our [templates GitLab repository](https://gitlab.com/tgdp/templates).

## Introduction

An SDK getting started guide helps developers install, configure, and run a software development kit (SDK) for the first time.

This template guide and template are intended for developer-facing SDK documentation, but you can adapt them for internal SDKs or partner integrations as needed.

The goal of a getting started guide is to help developers quickly achieve their first successful result using clear, linear steps and a minimal working example. It focuses on action and outcomes rather than complete technical coverage.

SDK getting started guides are often the first documentation developers read when evaluating an SDK. They are usually updated alongside SDK releases to ensure that installation instructions, setup steps, and code examples still work with the updated SDK.

The following table highlights how an SDK getting started guide differs from a generic getting started guide:

| Criteria | SDK getting started | Generic getting started | Hello World tutorial |
| --- | --- | --- | --- |
| Focus | Focused on helping users quickly start using a specific SDK. | Focused on helping users quickly start with a product, platform, or service. | Focused on helping developers create and run a minimal working example. |
| Audience | Written for developers or technical users. | Written for a general audience; it may include non-technical users. | Written for developers who want to try a programming language, framework, or SDK. |
| Content | Includes installation, configuration, and a first working code example. | Includes basic setup, account creation, or introductory steps. | Includes basic setup and a simple code example, such as printing "Hello, World!". |
| Language | Uses technical and developer-oriented language. | Uses plain, simple language understandable by most users. | Uses technical language and basic programming concepts. |
| Scope | Narrow in scope, focused on code and SDK usage. | Broader in scope, covering general usage or concepts. | Narrow in scope, focused on demonstrating a basic working example. |
| Outcome | Optimized for early success in software development with that SDK. | Optimized for getting started with the product or service without deep technical knowledge. | Helps developers verify that their development environment works and understand basic program execution. |

## Why do I need an SDK getting started?

SDK getting started guides help developers quickly install, configure, and use an SDK for the first time.

They reduce friction, prevent common setup issues, and give developers confidence in the SDK by guiding them to a first successful outcome.

Providing a clear getting started guide increases adoption, reduces support requests, and ensures users can evaluate and integrate your  SDK effectively.

## SDK getting started best practices

- Focus on a single, working example that demonstrates immediate value.
- Keep steps linear and minimal, avoiding unnecessary details.
- Keep guides environment- and language-specific. Use separate guides when setup requirements or workflows differ significantly between ecosystems. If the overall workflow is the same, use tabs to provide language-specific installation commands, tools, and code examples. For example, a Java guide might use Maven or Gradle, while a Node.js guide might use npm or yarn. Avoid mixing runtimes, tools, or code from different ecosystems in the same instructions.
- Use copy-paste-ready commands and configuration examples.
- Use consistent placeholder conventions in code examples. Use descriptive, uppercase placeholders with underscores, such as API_KEY or PROJECT_ID. Explain what each placeholder represents and what value developers need to provide. For more guidance, see Google's [Format
  placeholders](https://developers.google.com/style/placeholders) guide.
- Use admonitions to highlight important information, such as security warnings and common pitfalls.
- Link to advanced tutorials and full API reference for deeper learning at the end of the guide.

## Content of the SDK getting started template

The SDK getting started template follows a linear, task-focused structure designed to help developers achieve a first successful result as quickly as possible. Each section corresponds to a concrete step in the developer journey, from understanding the goal to running a working example.

The template includes the following sections, presented in the order in which developers should complete them.

### About the "Overview" section

Use this section to provide a one-paragraph, high-level summary of the guide.

- Explain:
  - What the SDK is used for.
  - What the developer will build or achieve.
  - What "done" looks like at the end of the guide.
- Focus on outcomes, not features. Explain what developers will achieve with the SDK rather than listing its capabilities. For example, describe the working application they will build, not just the features they will use.
- Avoid deep technical details or marketing language. Focus on the guide's purpose and expected outcome rather than explaining implementation details or promoting the SDK.

For example, "By the end of this guide, you'll have a working application using {SDK Name}, including authentication, configuration, and a first API call."

### About the "Prerequisites" section

List everything the developer must have before starting the guide.

- Include:
  - Supported programming languages and frameworks.
  - System requirements (runtime versions, operating systems).
  - Required accounts, API keys, or credentials.
  - Any other setup steps that must be completed before starting. For example,
    creating a project or configuring permissions.

- Use bullet points and be explicit.
- If setup steps are required, link to external documentation rather than describing them in detail here.

For example:

- Node.js v18 or higher
- npm v9 or higher
- An account with an API key
- Basic knowledge of JavaScript

### About the "Install the SDK" section

Describe how to install the SDK using the recommended package managers.

- Provide copy-paste-ready installation commands, formatted clearly so developers can run them directly in their terminal.
- Use the most common installation methods within the same ecosystem. For example, npm/yarn/pnpm for Node.js, pip/Poetry for Python, Maven/Gradle for Java. You can use tabs to clearly separate them.
- Include peer dependencies only if required.
- Include a short verification step so users can confirm the SDK was installed successfully.
- Avoid listing alternative installation methods unless absolutely necessary.

For example:

```bash
# Install StarshipSDK
npm install starship-sdk

# Alternative package managers (only if needed)
yarn add starship-sdk
pnpm add starship-sdk
```

```javascript
// Verify installation
import { SDKClient } from "{starship-sdk}";

console.log("SDK loaded successfully");
```

### About the "Configure the SDK" section

Explain how to configure the SDK so it can authenticate and connect. Include:

- **Required environment variables**. Tell developers which variables they need to set and how to set them.
  For example: Set the STARSHIP_API_KEY environment variable to your API key before running the application.
- **API keys or project identifiers**. Explain where developers can find the required values and where to use them.
  For example: Replace PROJECT_ID with your project ID. You can find it in your project settings in the developer console.
- **Minimal configuration objects**. Show the smallest configuration object needed to initialize the SDK, and explain which values developers need to provide.

  For example:

```javascript
// config.js
module.exports = {
  apiKey: process.env.STARSHIP_API_KEY,
  projectId: 'PROJECT_ID'
};
```

Provide a short, working code example that users can adapt. Use descriptive placeholders and explain what developers need to replace. Include only the configuration required for the first successful use case. Link to advanced configuration documentation instead of expanding this section.

### About the "Initialize the SDK in your application" section

Explain how to initialize the SDK at the application level. This step can include:

- **Global clients**. Show how to create a client instance and make it available throughout the application.

  For example:

  Create an SDK client using the configuration from the previous step. Export
  the client so other parts of your application can reuse it.

- **Providers or context wrappers.** Explain how to add the SDK provider or context wrapper to the application and make the client available to child components.

  For example:

  Wrap your React application in the StarshipProvider component to make the SDK
  client available to your components.

- **Framework-specific setup.** Describe initialization patterns for supported frameworks, such as React, Angular, and Vue.

  For example:

  In Angular, register the SDK client in the application providers so it can be injected into your services and components.

  If multiple frameworks are supported, use tabs to organize framework-specific instructions and code examples. Keep examples minimal and focused solely on initialization.

For example:

```javascript
// app.js
const StarshipSDK = require('starship-sdk');
const config = require('./config');

const client = new StarshipSDK.Client({
  apiKey: config.apiKey,
  environment: config.environment,
});

module.exports = client;
```

### About the "Build your first {use case}" section

This is the most important section of the guide. Show developers how to use the SDK to complete a specific task and demonstrate one of its core capabilities.

Include:

- **A representative use case.** Choose a simple task that demonstrates a core SDK capability, such as retrieving data, creating a resource, or making an API request.
- **A working code example.** Provide all the code developers need to perform the task. Use actual SDK methods and valid parameters. Build on the configuration and initialization from the previous sections.
- **Code comments.** Add brief comments to explain key steps, such as calling an SDK method and using the returned data. Focus on steps that might not be immediately clear to developers. Avoid comments that simply repeat what the code does.

Avoid placeholders that require significant interpretation. Explain what developers need to replace and where to obtain those values. The example should work if developers have followed the previous steps.

Use the same API, entities, and terminology throughout the guide.

The following example retrieves details about the Millennium Falcon and prints
its name and manufacturer:

```javascript
// Import the SDK client initialized in the previous sections.
const client = require('./app');
async function main() {
  // Retrieve details about the Millennium Falcon.
  const ship = await client.getStarship('millennium-falcon');

  // Print the ship's name and manufacturer.
  console.log('Ship Name:', ship.name);
  console.log('Manufacturer:', ship.manufacturer);
}

main();
```

### About the "Run and verify" section

Explain how to run the application or script and confirm that it was successfully completed.

Include:

- **Commands to start the app or run the example.** Provide the command developers need to execute and briefly explain what it does.
  For example, this command runs the application and retrieves ship details using the SDK:

```bash
node app.js
```

- **Instructions for accessing the result.** If the example starts a web application or exposes a local endpoint, provide the URL developers need to open or access.

  For example, the following URL opens the locally running application in a browser:

```text
http://localhost:3000
```

- **Expected output**. Show what developers should see in the console, UI, or returned data so they can verify that the example worked. Explain what the output confirms.

  For example, matching results indicate that the SDK successfully connected to the API and retrieved the expected data:

```text
Ship Name: Millennium Falcon
Manufacturer: Corellian Engineering Corporation
```

### About the "Next steps" section

Guide developers toward deeper learning.

Include:

- Full API reference.
- Advanced tutorials.
- Troubleshooting resources.
- Contact or support information.

Keep it concise and actionable.

For example:

- Explore the full StarshipSDK API reference.
- Learn how to update or delete starships in advanced tutorials.
- Visit support if you encounter issues.

> Explore other templates from [The Good Docs Project](https://thegooddocsproject.dev/). Use our [feedback form](https://thegooddocsproject.dev/feedback/?template=SDK%20getting%20started%20guide) to give feedback on this template.
