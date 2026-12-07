"""Native Windows interface for AudioVault Desktop."""
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlencode

import wx

from catalog import AudioVault, BASE, SignInRequired


CATEGORIES = ("All movies and TV shows", "Movies", "TV shows")
KINDS = ("movies", "shows")
ERRORS = (OSError, ValueError, HTTPException)


class Window(wx.Frame):
    def __init__(self):
        super().__init__(None, title="AudioVault", size=(800, 560))
        self.account = AudioVault()
        self.catalog = ThreadPoolExecutor(max_workers=2)
        self.transfers = ThreadPoolExecutor(max_workers=1)
        self.folder = Path.home() / "Downloads"
        self.generation = 0
        self.depth = 1
        self.titles = []
        self.loading = False
        self.downloading = False
        self.closed = False

        panel = wx.Panel(self)
        layout = wx.BoxSizer(wx.VERTICAL)
        self.category = wx.Choice(panel, choices=CATEGORIES, name="Category")
        self.category.SetSelection(0)
        self.search = wx.SearchCtrl(panel, style=wx.TE_PROCESS_ENTER, name="Search titles")
        self.results = wx.ListBox(panel, name="Catalog results")
        self.more = wx.Button(panel, label="Load &more results")
        download = wx.Button(panel, label="&Download selected title")
        self.status = wx.StaticText(panel, label="Loading AudioVault catalog…")
        for label, control, proportion in (
            ("Category", self.category, 0), ("Search titles", self.search, 0),
            ("Catalog results", self.results, 1), (None, self.more, 0),
            (None, download, 0), (None, self.status, 0),
        ):
            if label:
                layout.Add(wx.StaticText(panel, label=label), 0, wx.LEFT | wx.TOP, 10)
            layout.Add(control, proportion, wx.EXPAND | wx.ALL, 8)
        panel.SetSizer(layout)

        self.category.Bind(wx.EVT_CHOICE, self.filters_changed)
        self.search.Bind(wx.EVT_TEXT, self.filters_changed)
        self.search.Bind(wx.EVT_TEXT_ENTER, lambda _: self.results.SetFocus())
        self.results.Bind(wx.EVT_LISTBOX_DCLICK, self.download)
        self.results.Bind(wx.EVT_KEY_DOWN, self.results_key)
        self.more.Bind(wx.EVT_BUTTON, self.load_more)
        download.Bind(wx.EVT_BUTTON, self.download)
        self.Bind(wx.EVT_CLOSE, self.close)
        self.search_delay = None
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.refresh, self.timer)
        self.timer.Start(120_000)
        self.fetch()
        self.category.SetFocus()

    def filters_changed(self, _event):
        self.generation += 1
        self.depth = 1
        self.titles = []
        self.results.Clear()
        self.more.Disable()
        self.status.SetLabel("Searching AudioVault…")
        if self.search_delay is not None:
            self.search_delay.Stop()
        self.search_delay = wx.CallLater(300, self.fetch)

    def refresh(self, _event):
        if not self.loading and self.search_delay is None:
            self.fetch(refreshing=True)

    def load_more(self, _event):
        if not self.loading:
            self.depth += 1
            self.fetch()

    def fetch(self, refreshing=False):
        self.search_delay = None
        generation, depth = self.generation, self.depth
        selection = self.category.GetSelection()
        kinds = (KINDS[selection - 1],) if selection else KINDS
        query = self.search.GetValue().strip()
        suffix = "?" + urlencode({"search": query}) if query else ""
        self.loading = True
        self.more.Disable()
        if not refreshing:
            self.status.SetLabel("Loading AudioVault catalog…")

        def fetch_pages():
            client = AudioVault()
            titles = {}
            more = False
            try:
                for kind in kinds:
                    url = f"{BASE}/{kind}{suffix}"
                    for _ in range(depth):
                        if not url:
                            break
                        items, url = client.page(kind, url)
                        titles.update((item.url, item) for item in items)
                    more |= bool(url)
            except ERRORS as error:
                wx.CallAfter(self.show_pages, generation, [], True, str(error))
            else:
                ordered = sorted(titles.values(), key=lambda title: title.name.casefold())
                wx.CallAfter(self.show_pages, generation, ordered, more, None)

        self.catalog.submit(fetch_pages)

    def show_pages(self, generation, titles, more, error):
        if self.closed or generation != self.generation:
            return
        self.loading = False
        self.more.Enable(more)
        if error:
            self.more.SetLabel("&Retry loading results")
            self.depth = max(0, self.depth - 1)
            self.status.SetLabel(error)
            return
        self.more.SetLabel("Load &more results")
        if titles != self.titles:
            index = self.results.GetSelection()
            selected = self.titles[index].url if index != wx.NOT_FOUND else None
            self.titles = titles
            self.results.Set([f"{title.name} ({title.category})" for title in titles])
            if titles:
                index = next((i for i, title in enumerate(titles) if title.url == selected),
                             max(0, min(index, len(titles) - 1)))
                self.results.SetSelection(index)
        if not self.downloading:
            self.status.SetLabel(f"{len(titles)} catalog results.")

    def results_key(self, event):
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.download(event)
        else:
            event.Skip()

    def download(self, _event):
        index = self.results.GetSelection()
        if self.downloading or index == wx.NOT_FOUND:
            return
        title = self.titles[index]
        start = self.folder if self.folder.is_dir() else Path.home()
        with wx.DirDialog(self, "Choose download folder", defaultPath=str(start)) as picker:
            if picker.ShowModal() != wx.ID_OK:
                return
            self.folder = Path(picker.GetPath())
        folder = self.folder
        self.downloading = True
        self.status.SetLabel(f"Downloading {title.name}…")

        def transfer():
            try:
                destination = self.account.download_with_sign_in(title, folder)
            except SignInRequired:
                wx.CallAfter(self.finish, "AudioVault could not start the public account session.", True)
            except ERRORS as error:
                wx.CallAfter(self.finish, f"Download failed. {error}", True)
            else:
                wx.CallAfter(self.finish, f"Saved to {destination}", False)

        self.transfers.submit(transfer)

    def finish(self, message, failed):
        if self.closed:
            return
        self.downloading = False
        self.status.SetLabel(message)
        icon = wx.ICON_ERROR if failed else wx.ICON_INFORMATION
        wx.MessageBox(message, "AudioVault", wx.OK | icon, self)

    def close(self, event):
        if self.downloading and event.CanVeto():
            wx.MessageBox("Wait for the current download to finish before closing.",
                          "AudioVault", wx.OK | wx.ICON_INFORMATION, self)
            event.Veto()
            return
        self.closed = True
        self.timer.Stop()
        if self.search_delay is not None:
            self.search_delay.Stop()
        self.catalog.shutdown(wait=False, cancel_futures=True)
        self.transfers.shutdown(wait=False, cancel_futures=True)
        event.Skip()


if __name__ == "__main__":
    app = wx.App()
    Window().Show()
    app.MainLoop()
