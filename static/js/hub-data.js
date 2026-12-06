/**
 * Supabase bridge used by the player workspace.
 *
 * Load before dashboard.html's inline script. When the project is not
 * configured, `window.HubData.configured` is false and the workspace keeps
 * writing to local storage, exactly as it did before Supabase existed.
 */
(function () {
    "use strict";

    var token = null;
    var config = { url: "", key: "", configured: false };
    var ready = loadConfig();

    function loadConfig() {
        return fetch("/api/sb/config/", { headers: { "Accept": "application/json" } })
            .then(function (response) {
                return response.ok ? response.json() : null;
            })
            .then(function (payload) {
                if (!payload) return;
                config = payload;

                var stored = null;
                try {
                    stored = localStorage.getItem("eh.sb.token");
                } catch (error) {
                    stored = null;
                }
                token = stored || payload.session || null;
            })
            .catch(function () {
                // Leaves the workspace on local storage.
            });
    }

    function setToken(value) {
        token = value || null;
        try {
            if (token) {
                localStorage.setItem("eh.sb.token", token);
            } else {
                localStorage.removeItem("eh.sb.token");
            }
        } catch (error) {
            // Storage can be blocked; the session still lives in memory.
        }
    }

    function call(table, action, payload) {
        return ready
            .then(function () {
                if (!config.configured || !token) return { local: true };

                var body = Object.assign({ table: table, action: action }, payload || {});
                return fetch("/api/sb/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "x-sb-token": token
                    },
                    body: JSON.stringify(body)
                }).then(function (response) {
                    return response.json().catch(function () {
                        return { error: "Unreadable response" };
                    }).then(function (data) {
                        return response.ok ? data : Object.assign({ local: true, error: data.error }, data);
                    });
                });
            })
            .catch(function () {
                return { local: true };
            });
    }

    window.HubData = {
        get configured() {
            return Boolean(config.configured);
        },
        get url() {
            return config.url;
        },
        isSignedIn: function () {
            return Boolean(token) || Boolean(config.session);
        },
        signIn: function (email, password) {
            return ready.then(function () {
                if (!config.configured) return { local: true };
                return fetch("/api/sb/session/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ action: "signin", email: email, password: password })
                }).then(function (response) {
                    return response.json().then(function (data) {
                        if (response.ok && data.ok) {
                            setToken(data.access_token || null);
                            return { ok: true, linked: data.linked !== false };
                        }
                        return { ok: false, error: data.error || "Sign in failed" };
                    });
                });
            });
        },
        signOut: function () {
            setToken(null);
            return fetch("/api/sb/session/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ action: "signout" })
            }).catch(function () {
                return null;
            });
        },
        select: function (table, filters, columns) {
            return call(table, "select", { filters: filters || {}, columns: columns || "*" });
        },
        insert: function (table, rows) {
            return call(table, "insert", { rows: Array.isArray(rows) ? rows : [rows] });
        },
        update: function (table, rows, filters) {
            return call(table, "update", { rows: rows, filters: filters || {} });
        },
        remove: function (table, filters) {
            return call(table, "delete", { filters: filters || {} });
        }
    };
})();
