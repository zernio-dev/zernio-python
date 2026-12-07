SUPPORT_TERMINAL_STATUSES = frozenset({"completed", "failed", "needs_human"})
SUPPORT_NEEDS_API_KEY = "The Support Assistant needs an unrestricted Zernio API key. OAuth connectors (claude.ai, ChatGPT) and restricted or profile-scoped keys cannot use it: connect this server with an API key in the Authorization header."
SUPPORT_QUESTION_STILL_SUBMITTING = "This exact question is still being submitted. Call support_ask again with the same arguments in a few seconds."
