# Owner setup guide

Two accounts need setting up before the email agent can run on real
mail. Both must be done by the business owner, because both are tied to
the business's billing and the business's email.

Allow about 30 minutes in total. Part 2 is easier on a screen-share
with the developer.

The exact button names on these sites change from time to time. If a
screen looks different from what is described here, the step itself is
still the same.

---

## Part 1 — OpenAI API account (about 10 minutes)

This is what the agents use to think. It is separate from a ChatGPT
subscription and is billed by usage.

1. Go to **platform.openai.com** and sign up with the business email.
2. **Add credit.** Open **Settings → Billing**, add a card, and buy a
   small amount of credit. $10 is plenty to start.
3. **Turn off auto-reload**, or give it a low monthly limit. This caps
   what can be spent without you noticing.
4. **Create a project** named `landscape-agents` (project menu at the
   top of the page → **Create project**).
5. **Set a monthly budget** on that project. Open the project's
   **Limits** page and set a budget of $20, with an email alert.
6. **Create the key.** Open the project's **API keys** page and choose
   **Create new secret key**. Name it `landscape-agents`.
7. **Copy the key immediately** and save it in a password manager. It
   is shown only once.

**Handing the key to the developer:** share it through the password
manager, or read it out on a call. Do not send it by email or text. If
it is ever exposed, delete it on the same page and create a new one;
that takes one minute.

> A prepaid balance is not a hard stop: usage can run slightly past
> zero. The project budget in step 5 is the real safety limit.

---

## Part 2 — Gmail access (about 20 minutes)

This lets the agent read incoming mail and apply labels to it. You are
creating a private "app" that only exists inside your own Google
Workspace. No one outside the business can use it, and Google does not
need to review it.

You must be signed in as the Google Workspace administrator.

### 2a. Create the project

1. Go to **console.cloud.google.com** and sign in with the
   administrator account. Accept the terms if asked.
2. At the top of the page, open the project menu and choose
   **New project**. Name it `landscape-agents`. Check that
   **Organization** shows your business domain, then **Create**.
3. Make sure the new project is the one selected at the top.

### 2b. Turn on the Gmail API

4. In the search bar at the top, type **Gmail API**, open it, and
   click **Enable**.

### 2c. Set up the sign-in screen

5. In the search bar, type **Google Auth Platform** and open it. Click
   **Get started**.
6. **App name:** `Landscape Agents`. **Support email:** your own.
7. **Audience:** choose **Internal**. This is the important one: it
   limits the app to people inside your business.
8. Enter your email as the contact, agree to the policy, and
   **Create**.

> If **Internal** is not offered, the project was not created under
> your business's organization. Stop here and tell the developer.

### 2d. Create the client

9. Still in Google Auth Platform, open **Clients → Create client**.
10. **Application type:** **Desktop app**. **Name:** `landscape-agents`.
    Click **Create**.
11. **Download the JSON file** from the window that appears. The secret
    in it is shown only at this moment.

**Handing the file to the developer:** treat it like a password. Share
it through the password manager or a private shared Drive folder, not
as an email attachment.

### 2e. Approve access (later, with the developer)

This last step happens once the connection code is ready. A normal
Google sign-in window opens, you choose the mailbox the agent should
watch, and click **Allow**. That is the moment access is granted.

---

## What access you are granting

Being exact about this, because it is your inbox:

- **What the agent does in phase 1:** reads incoming email and adds
  labels such as `Agent/Lead`. It does not send, delete, archive, or
  move anything.
- **What Google's permission technically allows:** more than that.
  Google has no "read and label only" permission. The one that allows
  applying labels (`gmail.modify`) also allows composing and sending
  mail and moving mail to the trash. It does not allow permanent
  deletion. The limit on what the agent actually does is in our code,
  not in Google's permission.
- **Email content goes to OpenAI** to be sorted. OpenAI's API terms say
  API data is not used to train their models by default.

### Turning it off

You can cut off access at any time, without the developer:

- **Gmail:** myaccount.google.com → **Security** → **Third-party apps
  and services** → `Landscape Agents` → **Remove access**.
- **OpenAI:** delete the key on the project's **API keys** page.

---

## Checklist

- [ ] OpenAI account created, credit added
- [ ] Auto-reload off or limited; project budget set
- [ ] API key created and saved in the password manager
- [ ] Google Cloud project created under the business organization
- [ ] Gmail API enabled
- [ ] Sign-in screen set up with audience **Internal**
- [ ] Desktop client created, JSON file downloaded and saved
- [ ] Key and JSON file handed to the developer securely
