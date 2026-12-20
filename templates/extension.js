window.Śledzik = (function () {
    const script = document.currentScript;
    const BASE = script && script.src
        ? new URL(script.src, window.location.href).origin
        : window.location.origin;
    let authToken = null;
    let pendingAuthPromise = null;
    const SESSION_STORAGE_KEY = "śledzik.session";
    let sessionKey = null;
    let pendingSessionPromise = null;

    function setAuthToken(token) {
        authToken = token;
        if (!token) {
            setSessionKey(null);
        }
        try {
            if (token) {
                window.localStorage.setItem("authorization", token);
            } else {
                window.localStorage.removeItem("authorization");
            }
        } catch (error) {
            // Keep using the in-memory token when browser storage is unavailable.
        }
    }

    function getAuthToken() {
        if (!authToken) {
            try {
                authToken = window.localStorage.getItem("authorization");
            } catch (error) {
                // Browser storage may be disabled.
            }
        }
        return authToken;
    }

    function setSessionKey(key) {
        sessionKey = key;
        try {
            if (key) {
                window.sessionStorage.setItem(SESSION_STORAGE_KEY, key);
            } else {
                window.sessionStorage.removeItem(SESSION_STORAGE_KEY);
            }
        } catch (error) {
            // Keep using the in-memory session key when browser storage is unavailable.
        }
    }

    function getSessionKey() {
        if (!sessionKey) {
            try {
                sessionKey = window.sessionStorage.getItem(SESSION_STORAGE_KEY);
            } catch (error) {
                // Browser storage may be disabled.
            }
        }
        return sessionKey;
    }

    function getUrl(actionId) {
        if (typeof actionId === "string" && (
            actionId.startsWith("http://") ||
            actionId.startsWith("https://") ||
            actionId.startsWith("/")
        )) {
            return actionId;
        }
        return BASE + "/api/actions/" + encodeURIComponent(actionId) + "/hit/";
    }

    async function registerAnonymous() {
        if (!pendingAuthPromise) {
            pendingAuthPromise = (async () => {
                const response = await fetch(BASE + "/api/register/anonymous/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: "{}"
                });
                if (!response.ok) {
                    throw new Error("Anonymous registration failed with HTTP " + response.status);
                }
                const data = await response.json();
                if (data && data.token) {
                    setAuthToken(data.token);
                }
                return data;
            })().finally(() => {
                pendingAuthPromise = null;
            });
        }
        return pendingAuthPromise;
    }

    async function hit(actionOrUrl, token, userAuthToken, legacyAuthToken) {
        if (!token) {
            throw new Error("Token cannot be empty");
        }
        if (typeof token === "object" && token !== null && typeof token.token === "string") {
            token = token.token;
        }
        if (typeof token === "string" && !token.trim()) {
            throw new Error("Token cannot be empty");
        }

        const endpoint = getUrl(actionOrUrl);
        const headers = { "Content-Type": "application/json" };
        let auth = userAuthToken || legacyAuthToken || getAuthToken();
        if (!auth) {
            try {
                const regData = await registerAnonymous();
                auth = regData.token;
            } catch (error) {
                // Fall back if anonymous registration fails
            }
        }
        if (auth) {
            headers["Authorization"] = "Token " + auth;
        }

        const sendHit = async () => {
            const payload = {
                token: typeof token === "string" ? token.trim() : token
            };
            const existingSessionKey = getSessionKey();
            if (existingSessionKey) {
                payload.session = existingSessionKey;
            }
            const response = await fetch(endpoint, {
                method: "POST",
                headers: headers,
                body: JSON.stringify(payload),
                keepalive: true
            });
            if (response.ok) {
                try {
                    const data = await response.clone().json();
                    if (data && data.session) {
                        setSessionKey(data.session);
                    }
                } catch (error) {
                    // The hit response can still be used when it has no JSON session key.
                }
            }
            return response;
        };

        if (getSessionKey()) {
            return await sendHit();
        }
        if (!pendingSessionPromise) {
            pendingSessionPromise = sendHit();
            try {
                return await pendingSessionPromise;
            } finally {
                pendingSessionPromise = null;
            }
        }
        try {
            await pendingSessionPromise;
        } catch (error) {
            // A failed initial hit should not prevent this hit from being sent.
        }
        return await sendHit();
    }

    return {
        hit: hit,
        getUrl: getUrl,
        setAuthToken: setAuthToken,
        getAuthToken: getAuthToken,
        getSessionKey: getSessionKey,
        registerAnonymous: registerAnonymous
    };
})();
