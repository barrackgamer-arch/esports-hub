// Game taxonomy, mirrored from app_nova/conf.py on the backend branch.
// The keys are what the API validates; the labels are what players read.
// Keep this the only place the frontend spells a game.
window.HubGames = {
    order: ["PES", "COD", "PUBG", "FIFA", "VALORANT", "FORTNITE", "APEX", "OTHER"],
    labels: {
        PES: "PES / eFootball",
        COD: "Call of Duty",
        PUBG: "PUBG",
        FIFA: "FIFA",
        VALORANT: "Valorant",
        FORTNITE: "Fortnite",
        APEX: "Apex Legends",
        OTHER: "Other titles"
    },
    label: function (key) {
        return this.labels[(key || "").toUpperCase()] || this.labels.OTHER;
    },
    isValid: function (key) {
        return this.order.indexOf((key || "").toUpperCase()) !== -1;
    }
};
