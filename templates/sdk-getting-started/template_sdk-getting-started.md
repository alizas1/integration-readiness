# {SDK Name} getting started guide

> If you need more information about how to fill in this template, read the accompanying [guide](guide_sdk-getting-started.md).
>
> This template includes writing instructions and boilerplate text that you can customize, use as-is, or completely replace with your own text. This text is indicated in {curly brackets}. Make sure you replace the placeholders with your own text.

## Overview

{One-paragraph high-level summary of the getting started guide. Explain what developers will achieve by following this guide. For example, "By the end of this guide, you'll have a working application using {SDK Name}, with authentication, configuration, and a first feature implemented."}

## Prerequisites

Before you begin, make sure you have:

- {Supported programming languages and frameworks, for example, JavaScript, Python, React.}
- {System requirements, for example, Node.js v18+, Android 12+, iOS 14+.}
- {Accounts, API keys, or credentials required.}

## Install the SDK

{Provide step-by-step instructions explaining how to install SDK client. Add a step at the end of the procedure to verify the SDK is installed correctly.

For example:}

1. Install the SDK using your preferred package manager:

   ```bash
   npm install {sdk-package-name}
   yarn add {sdk-package-name}
   pnpm add {sdk-package-name}
   ```

2. Confirm the SDK is correctly installed by ensuring it loads successfully in your runtime environment:

   ```javascript
   import { SDKClient } from "{sdk-package-name}";

   console.log("SDK loaded successfully");
   ```

## Configure the SDK

{Explain how to configure the SDK using credentials, project keys, or environment-specific settings, depending on the runtime. Present the configuration as an ordered list of steps when developers need to perform actions in sequence.

For example:

1. {Set the required environment variables or securely store credentials.}
2. {Create a configuration object using the required credentials and project identifiers.}
3. {Specify the target environment, such as sandbox or production, if applicable.}

Include a minimal, working code example that developers can adapt.}

```javascript
import { SDKClient } from "{sdk-package-name}";

const client = new SDKClient({
  apiKey: process.env.SDK_API_KEY,
  projectId: "YOUR_PROJECT_ID",
});
```

## Initialize the SDK in your application

{Explain how to initialize the configured SDK client and make it available to the parts of the application that need it. Describe the initialization pattern relevant to the SDK and target environment.}

{Provide a minimal, working code example. Explain where the code belongs in the application and how other parts of the application access the client. If the SDK supports multiple frameworks, use tabs for framework-specific examples.}

{For example:

The following example initializes the Starship SDK client using the configuration defined in config.js and exports it for use throughout the application.}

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

## Build your first {use case}

{Introduce a simple, meaningful use case that demonstrates one of the SDK's core capabilities. Explain what developers will accomplish.

Provide a complete, working code example that builds on the configuration and initialization from the previous sections. Include the required SDK methods, parameters, and imports. Add comments where they help explain the code.

If the example requires developers to replace any values, explain what those values represent and where to obtain them. Avoid placeholders that require significant interpretation.}

{For example:

Retrieve details about a starship using the SDK:}

```javascript
// Import the initialized SDK client.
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

## Run and verify

1. {Explain how to start the application or run the example. Provide the exact command, specify where to run it (if relevant), and mention any additional steps required.}

   ```bash
   npm run dev
   ```

2. {If applicable, provide the URL developers need to open or the endpoint they need to access.}

   ```text
   http://localhost:3000
   ```

3. {Describe what developers should see after running the example or accessing the application. Provide a representative output, such as a console message, API response, or UI element, and explain what it confirms.}

   ```text
   Ship Name: Millennium Falcon
   Manufacturer: Corellian Engineering Corporation
   ```

## Next steps

- {[Full API Reference](http://{link-to-api-reference})}
- {[Advanced Tutorials](http://{link-to-tutorials})}
- {[Troubleshooting](http://{link-to-faq})}
- {[Support](http://{link-to-support})}

> Explore other templates from [The Good Docs Project](https://thegooddocsproject.dev/). Use our [feedback form](https://thegooddocsproject.dev/feedback/?template=SDK%20getting%20started) to give feedback on this template.
