initCrudPage({
  key: "teaching", title: "Teaching experience", subtitle: "Institutions where you have taught.",
  singular: "teaching role", endpoint: "/api/teaching/",
  emptyTitle: "No teaching experience yet", emptyText: "Add the institutions and subjects you have taught.",
  fields: [
    { name: "institution", label: "Institution", required: true, full: true },
    { name: "designation", label: "Designation" },
    { name: "subject", label: "Subject" },
    { name: "years_of_experience", label: "Years of experience", type: "number", step: "any" },
    { name: "start_year", label: "Start year", type: "number" },
    { name: "end_year", label: "End year", type: "number" }
  ],
  columns: [
    { label: "Institution", render: (i) => titleCell(i.institution) },
    { label: "Designation", render: (i) => cellText(i.designation) },
    { label: "Subject", render: (i) => cellText(i.subject) },
    { label: "Years", render: (i) => cellText(i.years_of_experience) },
    { label: "Start", render: (i) => cellText(i.start_year) },
    { label: "End", render: (i) => cellText(i.end_year) }
  ],
  itemName: (i) => i.institution
});
