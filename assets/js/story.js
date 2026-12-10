// story.js — forwards old story links to each story's own page.
//
// Since 10 Dec 2026 every news story has its own page at /news/<id>/
// (title, description, canonical address and social preview written in).
// Old links of the form /news/story.html?id=<id> are still out there in
// social posts and emails, so this page forwards them to the new address.
// An unknown or missing id shows "Article not found" (the page is noindex).
document.addEventListener("DOMContentLoaded", function () {
    var basePath = (function () {
        var path = window.location.pathname;
        var repoName = "eng40s-website";
        if (path.startsWith("/" + repoName + "/") || path === "/" + repoName) {
            return "/" + repoName;
        }
        return "";
    })();

    var storyId = new URLSearchParams(window.location.search).get("id");

    function notFound() {
        document.getElementById("story-headline").textContent = "Article Not Found";
        document.getElementById("story-container").innerHTML =
            "<p>Sorry, we couldn't find that story. Please see the latest stories on the News page.</p>";
    }

    if (!storyId) {
        notFound();
        return;
    }

    fetch(basePath + "/assets/data/news.json")
        .then(function (res) { return res.json(); })
        .then(function (news) {
            var known = news.some(function (n) { return n.id === storyId; });
            if (!known) {
                notFound();
                return;
            }
            window.location.replace(basePath + "/news/" + encodeURIComponent(storyId) + "/");
        })
        .catch(function () {
            // If the story list can't be read, still try the new address.
            window.location.replace(basePath + "/news/" + encodeURIComponent(storyId) + "/");
        });
});
