const express = require("express");
const app = express();
const PORT = process.env.PORT || 8080;

// Serve static files from public/
app.use(express.static("public"));

// Root route
app.get("/", (req, res) => {
  res.sendFile(__dirname + "/public/index.html");
});

// Start server
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
