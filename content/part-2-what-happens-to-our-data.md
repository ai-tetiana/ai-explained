# What Happens to Our Data When We Use AI?

*This article reflects my personal views, understanding and experience. It does not represent the views of my employer.*

*It was partly inspired by [Careless People](https://www.panmacmillan.com/authors/sarah-wynn-williams/careless-people/9781035065950) by Sarah Wynn-Williams and discussions with Nick Martin, Principal of [Samuel Whitbread Academy](https://www.linkedin.com/in/samuel-whitbread-academy-7a22663a7/). For me, the common thread is awareness and understanding of what lies behind the tools we use, so we can retain as much control as possible.*

## Intro

If an LLM does not know something about us, what happens when we give it that information? We will look at how user data can be processed, stored and used by AI services, and explore concepts such as data retention, training on user data and Zero Data Retention (ZDR).

You might open ChatGPT to find the best recipe for lasagne. Or ask Google Gemini to help you plan a holiday. Perhaps you use Anthropic's Claude to explain a mortgage offer.

Or you might work for a company that uses an AI assistant to assess suppliers, analyse customer feedback, process invoices or identify potential risks in financial documents.

Maybe you use a more complex AI solution involving several LLM calls, AI agents, database queries and external services working towards a business outcome.

These scenarios vary in scale and sensitivity. But they all have something in common: a data journey to follow, from the original request, through the systems that process it, to the response.

## The data journey: from request to response

The easiest way to understand what happens to your data is to follow the journey step by step.

![Data journey: existing context above-left; START → application → model host → END, with storage before, during and after the exchange below.](assets/data-journey-schema-refreshed.svg)

The application[^app] combines the user’s request and supplied data with selected context, then sends the prepared input to the model host for inference[^inference]. The generated response passes back through the application to the user or calling system. Along the way, data may already exist before the request, be held or saved during processing, and remain after the response — in the same or different systems.

[^app]: Here, an application, or app, means the software through which you use AI. This could be a chatbot such as ChatGPT or Claude, a business application, or a custom service called through an API.

[^inference]: If the term is unfamiliar, [Harvard’s AI Glossary](https://hsph.harvard.edu/advanced-learning-academy/news/ai-inference/) defines inference as *“the process of using a trained AI model to produce a result from new information.”* For an LLM, this means processing the supplied context and generating a response.

### Data preparation and context assembly

The journey starts when you send a message, upload a file or ask an application to perform a task. In an automated process, another system may start the same journey with an API call.

The application gathers the information available for the request: your latest question, attached files, conversation history and saved preferences. It can also add its pre-configured instructions for the assistant. Data preparation makes this information usable, for example by extracting text from an uploaded PDF.

For a business application, preparation might also involve retrieving internal policies or results from another system. The application should enforce the user's permissions when retrieving information.

Context assembly selects and combines what belongs in this particular model request; not everything available needs to be included.

Let's make this concrete with an imaginary person, Maya. She lives in Somerset and is planning to buy her first home. She uses an AI assistant for research, drafting emails and reviewing documents. After some earlier back and forth, she returns to the chat and uploads a new mortgage offer she has received.

The example below shows what Maya submits now and what the application may add. Her earlier conversation, preferences, personal information and the application instructions may already be available **before she sends this request**.

<!-- interactive:context:start -->
| Source | Example of content included in the model's input |
|---|---|
| Maya's latest question | “Explain this offer and flag the terms I should check carefully.” |
| Maya's uploaded mortgage offer | A short excerpt from `mortgage-offer.pdf`: “Loan amount: £220,000 over 25 years. The interest rate is fixed at 4.5% for the first two years, then changes to the lender's standard variable rate. A £999 product fee is payable on completion. Early repayment charges are 2% of the amount repaid in year one and 1% in year two.” Only part of the offer is shown here to keep the example readable. |
| Earlier conversation | Maya: “Find reviews of Willowbrook Bank from people who applied for a mortgage.”<br><br>Assistant: “Reviews are mixed. Positive feedback mentions helpful mortgage advisers and clear explanations. Recurring complaints concern slow application updates, repeated requests for documents and difficulty reaching the mortgage team.” |
| Saved preferences | “Keep responses short and concise. Use bullet points and plain English. Ground answers in the supplied information and say when something is missing.” |
| Saved information about Maya | “Maya is 34 and has two dependants.” Information she shared earlier. |
| Application instructions | “You are a general-purpose AI assistant. Help the user with their request. Be accurate, acknowledge uncertainty and do not invent facts or sources. Ask for clarification when needed. Follow the application's safety rules and instructions for using available tools.” |

*The bank, review summary, document excerpt and other example details are fictional. The application instructions are illustrative. Previously shared information must be available to the application and selected for this request to become part of the model's context.*
<!-- interactive:context:end -->

<!-- HTML interaction: render the example above once as a single context explorer, not as a table followed by a second component. Keep Maya's question and document content visible as the two fixed inputs. Provide four toggles for earlier conversation, saved preferences, saved information about Maya, and application instructions. Each enabled category displays its full example once in the assembled model input; switching it off removes that content, and switching it on restores it. Keep the same content in the schematic request preview, if retained, and update the added-context count. Use category names for toggle labels without repeating their full examples beside the controls. Do not include an external-information category. Provide the table as a static fallback only when the interactive component is unavailable. Explain that these switches illustrate context assembly rather than controls necessarily offered by a real chatbot. -->

**The model may receive more information than Maya sees in the chat box, so more data may start the journey than she expects.**

And that journey may cross borders: Maya is using a personal chatbot from her laptop in Somerset, but her data does not necessarily stay in the UK. Her original PDF may remain on her laptop while the chatbot provider saves an uploaded copy, chat history, preferences and personal details in its own or a hosting partner's data stores. For example, [OpenAI's privacy policy for UK and European users](https://openai.com/policies/eu-privacy-policy/#10-data-transfers) says personal data is processed and stored in the US and other countries where its partners and service providers operate. For Claude's personal plans, [Anthropic also explains](https://privacy.claude.com/en/articles/10458704-how-does-anthropic-protect-the-personal-data-of-claude-users) that data may be processed in countries where it or its partners operate, including transfers outside the UK and EEA. Inference happens on the servers hosting the model, which may be separate from the systems storing her files and chat history. **Maya's location, her data's storage location and the inference location can therefore all differ.**


### Building and sending the model request

Once the application has selected the context, it packages the information in the format expected by the model service: the system receiving the API call and providing access to the model. The structured data sent in that call is called the request payload.

For Maya, the payload may contain her question, selected conversation history, saved preferences, personal details and application instructions. It can also include her mortgage offer directly or as extracted content.

After the application sends the API call, the model service may still need to prepare the model's input. For example, if the API supports stored conversations, the request may reference a conversation whose earlier messages the model service retrieves.

The distinction is between what travels in this API call and what is ultimately supplied to the model. Some information travels directly in the payload; other information may already be stored by the model service and retrieved using references in the request.

Now, the prepared input is ready for inference.

### LLM inference: where the model runs

Once the input is ready, the model processes it and generates a response. This happens on the hardware hosting the model, with working data held in RAM and, where used, GPU or other accelerator memory.

Running a model needs capacity: memory for the model itself, space for the input and working data, and processing power to generate the answer. Large models commonly use GPUs or other accelerators; smaller models can run on a laptop. Longer inputs and more simultaneous requests increase the resources required.

In general, there are several options:

<!-- interactive:hosting:start -->
| Hosting arrangement | Where inference happens |
|---|---|
| Remote model hosted by a provider | Infrastructure operated by a service provider |
| Self-hosted model | Servers managed by the organisation or its chosen operator, in a data centre or cloud account |
| Model on a device | A laptop, phone or other local hardware capable of running it |
<!-- interactive:hosting:end -->

A self-hosted model can also run remotely; the distinction here is who operates it.


*I'll explore hosting arrangements and their capacity requirements in the next article, where we'll build a RAG application using a model on a device and a remote model.*

For Maya, the remote model processes the prepared input and generates an explanation of her mortgage offer. But before she sees it, the model service or chatbot application may format the generated response.

### Post-processing and returning the response

This processing may include formatting the explanation or adding links to relevant clauses in her mortgage offer.

Some processing involves **guardrails**: safeguards intended to keep the system's behaviour within defined rules for quality, format, safety, security or business behaviour.

Maya can set her own boundaries through instructions, such as “Do not repeat my full address or account details in your answers.” This instruction guides the model’s response but does not guarantee that sensitive details will be removed.
The application can enforce checks in its software, while the model provider can apply its own checks and supply safety instructions; the model's safety training also influences how it responds.

Guardrails can apply to both the incoming request and the outgoing response.

Request guardrails check incoming requests and may block them before the model processes them. For example, an access check at the application level may reject a request from an unauthorised user. During inference, a model can refuse a request asking for instructions to make a bomb because of its safety instructions.

Response guardrails check generated content before it reaches the user or a downstream step in the automated process. They may mask sensitive information, block harmful content or replace an unsuitable answer with a predefined message.

Instructions Maya adds may be saved in the chat or preferences, while application or provider rules may be stored in code, configuration files or databases.
If a separate guardrails service performs a check, it receives the content needed for that check, adding another step to the data journey.

But let’s get back to Maya. She receives an explanation of her mortgage offer, is happy with the answer and closes the chat. What happens to her data when she closes it?

## The data journey: how much can we control?

Closing the chat ends Maya's visible interaction with the assistant. As we have seen, it does not necessarily end the life of the information she shared or the data extracted or created along the way.

### What remains, and where?

Let's briefly recap where Maya's information may be stored.

Her uploaded mortgage offer may remain in file storage used by the chatbot provider, while her conversation and the explanation she received may be kept in its conversation databases.
Her age, number of dependants and response preferences may be saved separately as memory or account settings in the provider's databases.
The app may also save some information locally on her device.
If the app extracts text from her PDF or creates a search index, that data may be held in the provider's document-processing or search systems.

Data Maya cannot see in the chat interface, such as logs, may be kept in monitoring and security systems; inference caches may be held in memory or other storage on the infrastructure running the model. These can share infrastructure with the systems holding her files and chats, or use different servers, services and regions.

**So, there is no single “AI storage” location where Maya can go and see all the data held.** The information may be spread across several systems, on her device and on remote servers, including cloud services running in physical data centres that may be in different countries.

### How long is the data kept? Let’s talk about retention.

Retention means how long a particular record is kept. Who controls that depends on where the record lives.

- **On Maya's personal laptop:** she can decide when to delete the original PDF or an explanation she downloaded. Copies in the recycle bin, device backups or cloud-synced folders may need separate attention.
- **In the chatbot provider's systems:** the provider sets the available retention and deletion rules. Maya can use the controls offered for chats, uploaded files and saved memory, but she does not directly manage the underlying databases or schedules.
- **In a company-managed application:** the company sets retention requirements through its policies, and authorised administrators configure the controls the product supports.
- **In model-hosting, guardrail, monitoring or connected services:** each operator manages any retained content, caches, logs and backups under its policies or agreements with the app operator. These records may have different retention periods from the chat itself.

For example, [ChatGPT's retention documentation](https://help.openai.com/en/articles/8983778-chat-and-file-retention-in-chatgpt) says regular and archived chats remain saved until deleted or removed under an applicable workspace policy. Deleting a chat schedules its removal from OpenAI's systems within 30 days, subject to stated exceptions; separately saved files may need separate deletion. [Saved memory has its own controls](https://help.openai.com/en/articles/8590148-memory-in-chatgpt), so deleting Maya's conversation does not necessarily remove a remembered detail about her.

Images, audio and video can also have feature-specific retention rules. For example, [ChatGPT's Voice documentation](https://help.openai.com/en/articles/20001274-chatgpt-voice) also specifies retention periods for audio and video clips, with exceptions for security, safety and legal requirements. Safety review can create another exception: [OpenAI's API documentation](https://developers.openai.com/api/docs/guides/your-data#image-and-file-inputs) says images flagged as potentially containing child sexual abuse material are retained for manual review, even when Zero Data Retention is enabled.

**The retention policy for each system defines how long its records are kept, how deletion works and any exceptions for safety, security or legal requirements. But while the data remains in these systems, who can access it, and why?**

### Who can access the data, and for what?

Maya can see her messages, the answers she receives and any files still available through her account. Depending on the app, she can also review preferences and saved memories. She usually cannot inspect the complete input assembled for every model call, the provider's internal instructions, logs, caches or backups.

She can share what she can access, for example by sending someone an explanation or document, or using a shared-chat link where supported.

**Who else may read or review the data?**

Depending on the product, permissions and circumstances, people with access may include:

- Enterprise staff: authorised administrators, technical support, security and compliance teams. For example, a compliance officer at a UK company may review logs from its internal HR chatbot during an investigation, where their role permits it.
- Application and model-provider staff: authorised support engineers and safety reviewers. For example, an OpenAI support engineer handling a ChatGPT support case may review relevant diagnostic logs to investigate a failed document upload, where authorised.
- Staff at other service providers: authorised people supporting hosting, monitoring, guardrails or connected tools. For example, a Microsoft support engineer may review a file explicitly shared in a support case to investigate a text-extraction failure.
- Authorities: where disclosure is required by law. For example, a US provider may be required to supply specified account records in response to a valid US court order.

*These are illustrative scenarios; actual access depends on the service, permissions and applicable rules.*

**What can systems use the data for?**

**Direct use: completing the requested task**

Systems process the data to answer a question, analyse a document or carry out an action. This includes retrieving relevant context and applying preferences to tailor the response.

**Use beyond the requested task**

Data may also be used for safety checks, security monitoring, troubleshooting, service evaluation or model training, subject to the applicable terms, agreements and settings.

Both types of use can involve automated processing and, where authorised, human access. For example, an employee may review an AI-generated business report, or a support engineer may investigate an error.
Permission to access data for one purpose does not automatically authorise using it for another.

Control over your data starts with knowing who or what can use it, for which purposes, and under which rules. Let’s look at how that access and use can be managed.

### What can you control?

For personal use, control starts with what you share, which service you choose and the settings you use. An enterprise also needs to decide how its AI applications are built and operated, who can access the data and how it may be used.

| Area | Personal use | Enterprise use |
|---|---|---|
| **What is sent** | Share only what the task needs. For Maya, an extract of the relevant clause may be enough; remove unnecessary personal details before uploading it. | Limit retrieved records and model inputs. Keep unnecessary content out of prompts and logs. |
| **Context and access** | Review saved memories, preferences, connected apps and shared links. Remove information or connections you no longer need. | Enforce user and administrator permissions in the application, data sources and connected tools. Control support access and sharing. |
| **Permitted uses** | Check whether your chats, uploaded files and submitted feedback can be used to train models. Before using a temporary or private chat, check what is saved, for how long, and whether it can be used for training. | Agree how the model provider and other service providers may use the data, including for model training, evaluation and safety review. Configure the application and services to enforce those agreements. |
| **Retention and deletion** | Manage chats, files and saved memory separately. Check what deletion removes and when. | Set retention for uploads, extracted data, context, outputs, caches, logs and backups. Confirm the scope and exceptions of any Zero Data Retention arrangement. |
| **Locations** | Check where the provider may store and process data. If a location restriction you need is unavailable, choose a suitable service or avoid sharing that information. | Define allowed storage and processing regions, including fallback routes and support access. Verify that the deployed app follows those restrictions. |

**Maya can make informed choices about what she shares and which service she trusts. An enterprise needs to turn those choices into agreed requirements, technical controls and evidence that they work. In both cases, staying in control starts with understanding the data journey, knowing which parts you can change and which depend on someone else.**
