# Runbook guide

Thank you for downloading this template from The Good Docs Project\! Before using the template, read this template guide for information about how to complete each section. Want to explore more templates? Check them out in our [templates](https://gitlab.com/tgdp/templates) GitLab repository.

## Introduction

As defined by [Pager Duty](https://www.pagerduty.com/resources/learn/what-is-a-runbook/), "A runbook is a detailed ‘how-to’ guide for completing a commonly repeated task or procedure within a company’s IT operations process.” A successful runbook can help standardize processes, decrease the amount of time spent resolving issues, and empower new team members to complete tasks on their own. With a runbook, team members do not have to memorize procedures and can, instead, document and iteratively improve the tasks involved in the overall process.

Similarly, a playbook provides contextual and troubleshooting information to assist with identifying a potential incident or situation in which procedures must be followed.

| | Runbooks | Playbook | How-to guide |
| :---- | :---- | :---- | :---- |
| Target audience | IT team or technical support crew who need to respond to an incident or perform routine tasks. | Key members of relevant departments across an entire organization. | Members of a group who may not have had exposure to the case in question. |
| Content | Written for a particular audience who may have prior knowledge about a given scenario. | Written to inform and instruct a broad range of users about the steps required to accomplish a large, possibly longer-term goal. | Written in simpler terms to accommodate and support both technical and non-technical users through the process. |
| Purpose | Outlines a clear, concise method for responding to an incident or completing routine tasks within a specific department.  Step-by-step procedures for quick response to an incident or executing routine tasks. | Provides strategic and contextual information, which may include runbook-type procedures, for accomplishing a long-term goal. | To describe and guide users on how to complete a specific task. The instructions may be written in such a way to address many types of users with little to no technical background. |
| Scope | Addresses specific situations. | Broader scope with supplemental and contextual information and can include runbook-like content. | Specific task for an end user. |

Review the following additional resources for your runbook:

- To plug in your runbook information to a ready-made format, see the [Runbook template](template_runbook.md) document.
- For tips and best practices on researching, writing, and maintaining your runbook, see the [Runbook process](process_runbook.md) document.
- To see examples of other runbooks and the resources that supported the creation of these documents, see the [Runbook resources](resources_runbook.md) document.

## Why do I need a runbook?

Runbooks are a valuable and useful resource for the following reasons:

- Allow for a smooth transfer of operations between existing and new team members.
- Help maintain consistency in the operation of an application or service.
- Increase efficiency by streamlining the resolution process.

## Content of the runbook template

This section provides details about the sections in the runbook template.

### About the “Introduction” section

This section should detail the purpose, intended scope, and audience for the runbook. This section should include the specific process that will be covered in the runbook.

**Example**: The purpose of this runbook is to provide the necessary steps to perform a Windows OS patch. This runbook is intended for the Infrastructure team.

### About the “Roles and responsibilities” section

This section should list all groups involved in the support of the process and their responsibilities in the process. This information is best displayed as a list or table.

**Example**:

- Infrastructure Team: responsible for deploying Windows patches.
- Security Team: responsible for scanning for missing patches.

### About the “Contacts” section

This section should list the contact information for the individuals or groups involved in the process.

**Example**:

- DevOps team: devops@company.com
- IT team: support@company.com

### About the “Permissions” section

This section should list the permissions required to perform tasks within the process. Permissions might be access to pertinent files or applications necessary to complete a task.

**Example**:

- Administrator rights are required to install updates.
- Application user rights are required to check the application availability.

### About the “Procedures” section

Use this section to describe procedures involved in performing the overall process. Each process may become a subheading under your “Procedures” section with its own step-by-step instructions.

Here is an example of procedures that might be documented within a Windows server patching runbook:

**Prepare for OS Patch**

1. Identify the systems that must be patched.
2. Review the updates and current known issues.
3. Notify the users of the upcoming patch.

**Pre-Patch Checks**

1. Confirm the backup was successful.
2. Ensure there are no pending reboots.

**Deploy the Patches**

1. Download and install updates.
2. Reboot the system.

**Post-Patch Checks**

1. Confirm the installation was successful.
2. Confirm critical services are running.
3. Check the system logs.

### About the “Known issues and troubleshooting” section

Use this section to describe common issues and their resolution steps. Each common issue may become a subheading under this section; here is an example:

If the Windows patch fails due to insufficient space, complete the following steps:

1. Clear up disk space.
2. Restart your PC.
3. Try patching Windows again to confirm there is adequate disk space.

This section may also describe troubleshooting procedures. Troubleshooting procedures are different solutions a user can test to diagnose or resolve issues they encounter. Here is an example:

If the Windows update failed, try the following troubleshooting steps:

1. Verify your device is plugged in and connected to the internet.
2. Restart your PC and try the update again.
3. Run the Windows Update troubleshooter (**Settings > System > Troubleshoot > Other troubleshooters**).
4. If the update still fails, write down the error code that Windows Update shows and contact your IT support team.

### About the “Backup and recovery” section

Describe the steps necessary for backup and restoration. This section may only be necessary for IT processes where data or systems may need to be recovered; for example, system administrators may need to define backup and recovery steps when performing upgrades to servers to ensure data is not lost.

Here is an example of data backup steps:

1. Identify primary folders and critical system files.
2. Connect the external storage drive.
3. Verify the drive has enough free space for the backup.
4. Copy the identified folders and files to the external drive.
5. Open a few backed-up files to confirm they copied correctly.
6. Safely eject the drive and store it in a secure location.

Here is an example of data recovery steps:

1. Disconnect the affected system from the network.
2. Select the most recent, unaffected backup version.
3. Restore data from your backup media to the primary system.
4. Verify the restored files open correctly and are complete.
5. Reconnect the system to the network and confirm it works normally.

### About the “Incident management” section

In this section, list the procedures used to respond to an unplanned event or interruption in the process. This section may include a flowchart or step-by-step instructions.

Information in this section could answer the following questions:

- How does the runbook user identify that an incident is occurring?
- How does the runbook user determine the level of severity or impact of the incident?
- How should the runbook user resolve the incident?
- How should the runbook user document and share the lessons learned from this incident?

Note that an incident management process may be defined at your organization level.

### About the “Escalation procedures” section

This section should detail the process for escalating an incident to the appropriate team or individual when the incident cannot be quickly resolved.

Clearly define the escalation path from one group to another. This information may be depicted in a table, flowchart, or bulleted list. Define the criteria that the incident must meet before it is escalated. (For example, it has not been resolved in 24 hours.)

### About the “Supporting documentation” section

This section should include any necessary technical information. Here are some examples of technical documentation that may be included:

- API documentation
- System configurations
- Architecture diagrams

Explore other templates from [The Good Docs Project](https://gitlab.com/tgdp/templates). Use our [feedback form](https://thegooddocsproject.dev/feedback/) to give feedback on this template.
