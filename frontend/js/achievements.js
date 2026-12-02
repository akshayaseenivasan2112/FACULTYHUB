initCrudPage({
  key: "achievements", title: "Achievements", subtitle: "Awards, recognitions and other accomplishments.",
  singular: "achievement", endpoint: "/api/achievements/",
  emptyTitle: "No achievements yet", emptyText: "Add an award or recognition you have received.",
  fields: [
    { name: "title", label: "Title", required: true, full: true },
    { name: "description", label: "Description", type: "textarea", full: true },
    { name: "awarding_organization", label: "Awarding organization" },
    { name: "achievement_year", label: "Year", type: "number" }
  ],
  columns: [
    { label: "Achievement", render: (i) => titleCell(i.title, i.description) },
    { label: "Awarding organization", render: (i) => cellText(i.awarding_organization) },
    { label: "Year", render: (i) => cellText(i.achievement_year) }
  ],
  itemName: (i) => i.title
});
