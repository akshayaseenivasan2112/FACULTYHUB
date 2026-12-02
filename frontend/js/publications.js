initCrudPage({
  key: "publications", title: "Publications", subtitle: "Papers, articles and other published work.",
  singular: "publication", endpoint: "/api/publications/",
  emptyTitle: "No publications yet", emptyText: "Add your first publication to start your record.",
  fields: [
    { name: "title", label: "Title", required: true, full: true },
    { name: "journal", label: "Journal", full: true },
    { name: "publication_year", label: "Publication year", type: "number" },
    { name: "publication_type", label: "Publication type", suggest: ["Journal", "Conference", "Book chapter"] },
    { name: "doi", label: "DOI", full: true }
  ],
  columns: [
    { label: "Title", render: (i) => titleCell(i.title) },
    { label: "Journal", render: (i) => cellText(i.journal) },
    { label: "Year", render: (i) => cellText(i.publication_year) },
    { label: "Type", render: (i) => cellText(i.publication_type) },
    { label: "DOI", render: (i) => cellText(i.doi) }
  ],
  itemName: (i) => i.title
});
