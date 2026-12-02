initCrudPage({
  key: "education", title: "Education", subtitle: "Your degrees and qualifications.",
  singular: "education record", endpoint: "/api/education/",
  emptyTitle: "No education records yet", emptyText: "Add your degrees, starting with the highest.",
  fields: [
    { name: "degree", label: "Degree", required: true },
    { name: "specialization", label: "Specialization" },
    { name: "institution", label: "Institution", full: true },
    { name: "graduation_year", label: "Graduation year", type: "number" }
  ],
  columns: [
    { label: "Degree", render: (i) => titleCell(i.degree) },
    { label: "Specialization", render: (i) => cellText(i.specialization) },
    { label: "Institution", render: (i) => cellText(i.institution) },
    { label: "Graduation year", render: (i) => cellText(i.graduation_year) }
  ],
  itemName: (i) => i.degree
});
