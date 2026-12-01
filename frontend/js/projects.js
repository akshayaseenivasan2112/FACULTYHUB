initCrudPage({
  key: "projects", title: "Projects", subtitle: "Research and funded projects you have led or joined.",
  singular: "project", endpoint: "/api/projects/",
  emptyTitle: "No projects yet", emptyText: "Add a project to show your research and funding work.",
  fields: [
    { name: "title", label: "Title", required: true, full: true },
    { name: "description", label: "Description", type: "textarea", full: true },
    { name: "funding_agency", label: "Funding agency" },
    { name: "funding_amount", label: "Funding amount", type: "number", step: "any" },
    { name: "start_year", label: "Start year", type: "number" },
    { name: "end_year", label: "End year", type: "number" },
    { name: "status", label: "Status", suggest: ["Ongoing", "Completed"] }
  ],
  columns: [
    { label: "Project", render: (i) => titleCell(i.title, i.description) },
    { label: "Funding agency", render: (i) => cellText(i.funding_agency) },
    { label: "Amount", render: (i) => cellText(i.funding_amount != null ? Number(i.funding_amount).toLocaleString("en-IN") : "") },
    { label: "Start", render: (i) => cellText(i.start_year) },
    { label: "End", render: (i) => cellText(i.end_year) },
    { label: "Status", render: (i) => i.status ? '<span class="badge">' + esc(i.status) + "</span>" : cellText("") }
  ],
  itemName: (i) => i.title
});
