# SDK getting started process

> Thank you for downloading this template from The Good Docs Project! Before using the template, read this document for best practices about how to research, write, and maintain this type of content. Want to explore more templates? Check them out in our [templates GitLab repository](https://gitlab.com/tgdp/templates).

This SDK getting started guide helps developers quickly integrate the SDK and achieve their first successful outcome. It is intended for developers who may be new to the SDK or platform.

By following the SDK getting started guide, developers will:

- Understand what the SDK does and how it fits into their projects.
- Complete a simple, working example from zero to success.
- Avoid common pitfalls and speed up onboarding.

The SDK getting started process document provides guidance on researching, writing, and maintaining an SDK getting started guide.

## How to research an SDK getting started

Ensure that the content you produce is accurate, developer-friendly, and aligned with the SDK's core functionality and design patterns.

### Best practices

#### Start with the goal

Understand what the SDK does and how it's intended to be used, how it's structured, and the main steps a developer takes to get it working successfully.

Before writing anything, immerse yourself in the SDK ecosystem. If possible, personally experiment with and test the SDK.

If official documentation exists:

- Review the official documentation: overview, API reference, tutorials, sample projects, and release notes.
- Explore the repository: README, examples, issues, and discussions.
- Check recent changes to understand breaking changes or newly introduced patterns.

If documentation is missing:

- Treat the codebase as the source of truth.
- Analyze APIs, examples, and tests.
- Run the SDK and build a minimal working example. If the right starting point for the SDK isn't clear, collaborate with engineers or product managers to define what that example should demonstrate.

#### Talk to engineers

Collaborate with SDK engineers to understand what developers are trying to achieve and identify the right starting point for their projects. Discuss common pain points and first success paths.

Ask them:

- What is the intended onboarding flow:
  - What steps should a developer follow from installation to first success?
  - What is the simplest recommended path?
- What common integration mistakes do developers make?
- What questions appear most often in issues or support channels?
- What does "successful integration" mean from the SDK team's perspective, and how do they define that a developer has correctly set up and used the SDK:
  - What is the minimal outcome that proves the SDK works correctly? For example, first successful API response, completed transaction, rendered component.
  - What signals or logs confirm that everything is set up properly?
  - Are there internal benchmarks for a "good" integration, like performance, reliability, and correct usage?

Engineers can help you identify the most stable and recommended design patterns.

#### Map the first success workflow

A getting-started guide should optimize for the developer's first meaningful success. Ask yourself:

- What is the smallest useful outcome a developer can achieve?
- What are the exact steps from zero to working integration?
- Where are developers most likely to get stuck?

#### Check supported languages and platforms

Make sure you know which languages, frameworks, and OS versions are supported.

#### Look at similar SDK guides

Study getting started guides from other SDKs to see best practices in structure, clarity, and example quality.

You can also refer to the [SDK getting started resources](resources_sdk-getting-started.md) for additional examples and
inspiration. Keep in mind that the quality and relevance of external resources may change over time.

#### Identify prerequisites

Determine what the developer must have or know before starting, for example, accounts, API keys, and runtime versions.

### Example of applying best practices

If you're writing a getting started guide for StarshipSDK, you would first check the official StarshipAPI docs, note that it supports Node.js and Python, and investigate what developers should be able to achieve first.

Collaborate with developers, product managers, or sales engineers to identify the most valuable first experience. For example, you could walk through the existing getting started guide together, review common customer demos, or plan a new onboarding flow from end to end. Use these insights to define a realistic first-success scenario, validate that the SDK supports it, and agree on the scope before implementation.

The engineering team can then build the experience while you document the steps, prerequisites, and expected outcome.

## How to write an SDK getting started

Create content that allows developers to go from zero to a working example as quickly as possible.

### Best practices

#### Follow a linear, task-based structure

Structure the guide as an end-to-end workflow that takes developers from initial setup to a verified, working example:

Prerequisites → Installation → Configuration → Initialization → First Feature → Verification.

Developers need a predictable, step-by-step path. Keep the scope focused on achieving this first meaningful outcome rather than covering every SDK capability.

#### Use concise and clear language

Avoid unnecessary technical jargon or marketing fluff. Developers often skim guides. Clear, concise instructions reduce misinterpretation and speed up onboarding. Complex or abstract language increases cognitive load and slows learning.

#### Include working examples

Every code snippet should be copy-pasteable and demonstrate a real SDK feature. Developers learn best by doing. Working examples let them test their setup immediately, verify their environment, and gain confidence that the SDK works as intended.

If examples contain placeholders, clearly explain what developers need to replace with their own values, where to find those values, and how to configure them before running the code. For example, an API key or project ID.

#### Focus on outcomes

Explain what the developer will achieve in each step, not just what the code does. Developers care about results, not just implementation. Highlighting outcomes helps them understand the purpose of each step and reinforces learning.

Show the expected output at each important step so developers can compare their results and verify that everything works as intended.

#### Highlight important information with admonitions

Use clearly labeled info, warning, and note blocks to highlight environment variables, API keys, prerequisites, and common pitfalls. These blocks help developers spot important details without interrupting the main workflow.

For example:

- **Warning**: Never expose your API key in client-side code or commit it to version control. Store it securely as an environment variable.
- **Note**: Replace YOUR_API_KEY with your actual API key before running the example.

#### Keep the getting started guide environment- and language-specific

Separate instructions by environment and language, ensuring each getting started guide is self-contained and includes only the installation methods, tools, and code relevant to that specific ecosystem to avoid mixing runtimes and causing implementation errors. For example, a Java Getting Started guide should include only Maven/Gradle installation and Java code, while a Node.js guide should include only npm/yarn installation and JavaScript/TypeScript code. Never mix Python, iOS, or Android setup steps in the same guide.

#### Use consistent formatting

Headings, code blocks, and bullet points should follow a predictable pattern. Consistent formatting makes the guide easier to scan, reduces cognitive load, and reinforces patterns for future updates or additions.

Many developers scan documentation rather than read it linearly, often jumping directly to code examples. Make examples easy to find and ensure they include enough context to be understood and used independently of the surrounding explanations.

### Example of applying best practices

For StarshipSDK, write instructions that:

1. List Node.js and npm prerequisites.
2. Show `npm install starship-sdk.`
3. Include a working code snippet to fetch "Millennium Falcon" data.
4. Show expected console output to verify success.

This ensures the developer can complete the guide without guessing or unnecessarily troubleshooting.

## How to maintain the SDK getting started

Keep the guide up to date with SDK changes and ensure it remains useful to developers over time.

### Best practices

#### Version your guides

Clearly indicate which SDK version the documentation applies to. Update this information whenever new versions are released, especially if there are breaking changes or behavioral differences. If multiple versions are supported, provide separate instructions for each version.

#### Regularly test examples

Re-run every code snippet and setup instruction whenever the SDK is updated. This ensures examples still work and match the current API. If available, automated validation should be part of the release process. An automated check, usually in CI/CD, that runs the examples to ensure they still work.

For practical guidance, see:

- [How to Test Docs Code Examples](https://dacharycarey.com/2024/01/12/how-to-test-docs-code-examples/).
  The article explains how to turn documentation code examples into automated tests.

- Deno: [Documentation Tests](https://docs.deno.com/runtime/test/doc_tests/). The article demonstrates how to execute code examples embedded in Markdown files as tests.

#### Update prerequisites

Continuously review and update required environments, dependencies, and platform support, for example, Node.js versions, mobile OS support, and authentication requirements. Remove outdated or unsupported configurations.

#### Monitor developer feedback

Actively track GitHub issues, support tickets, forum posts, and internal feedback channels. Identify recurring questions or points of confusion and use them to improve clarity, add missing steps, or restructure the guide.

#### Link to advanced documentation

Regularly check that links to API references, tutorials, repositories, and support resources are still working and point to the latest version. Replace or update outdated references.

#### Archive deprecated content

If older SDK versions are still supported, separate them clearly or move them to an archive section. Avoid mixing outdated and current instructions to prevent confusion.

### Example of applying best practices

When StarshipSDK releases a new version that changes the `getStarship` method, update the code examples, installation instructions, and verify that the "Run and Verify" section outputs the expected data.

> Explore other templates from [The Good Docs
> Project](https://thegooddocsproject.dev/). Use our [feedback
> form](https://thegooddocsproject.dev/feedback/?template=SDK%20getting%20started%20process)
> to give feedback on this template.
