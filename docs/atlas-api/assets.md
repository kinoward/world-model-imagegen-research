# Assets

Upload, download, list, and delete the files your tasks read and write.

An asset is a file stored in your project: an image you upload for a task to
read, or a file a task writes. Every asset has an ID such as
`asset_01jexample000000000000000`. Tasks take that ID as input and return it
with their outputs.

Assets are private to the project that owns the API key. Their bytes are never
public. You send and fetch them through short-lived signed URLs.

The [CLI](/cli) runs each flow on this page as one command, such as
`worldlabs assets upload photo.jpg` and
`worldlabs assets download <asset-id> --out photo.jpg`.

## Asset states

```mermaid
stateDiagram-v2
  direction LR
  CREATED --> UPLOADING: createUploadUrl
  UPLOADING --> READY: completeUpload
```

| State       | Meaning                                                           |
| ----------- | ----------------------------------------------------------------- |
| `CREATED`   | The record exists and no upload URL has been requested.           |
| `UPLOADING` | An upload URL exists. The platform is waiting for the bytes.      |
| `READY`     | The bytes are stored and checked. Tasks and downloads can use it. |
| `DELETED`   | The asset was deleted. Requests for it return `404`.              |

Only a `READY` asset can be downloaded or used by a task. Two kinds of create
skip a state: an asset created from a URL or from inline bytes is `READY` in
the create response, and an asset created with `parts` starts in `UPLOADING`.

You can delete an asset in any state. An unfinished asset (`CREATED` or
`UPLOADING`) is deleted automatically two hours after it was created or last
given an upload URL.

## Add an asset

Every path starts with `POST /assets`. Choose the row that matches where the
file is now, and send only one of `url`, `base64`, or `parts`:

| The file is                                   | Send in `asset`      | The asset is `READY`    |
| --------------------------------------------- | -------------------- | ----------------------- |
| At a public HTTPS URL                         | `url`                | In the create response  |
| In memory and smaller than 10 MiB             | `base64`             | In the create response  |
| On disk, up to 1 GiB                          | Only a `displayName` | After `:completeUpload` |
| Several files for one image, up to 1 GiB each | `type` and `parts`   | After `:completeUpload` |

### Fetch a public URL

```bash
curl --fail-with-body --silent --show-error \
  --request POST "$WLT_API_BASE_URL/assets" \
  --header "WLT-Api-Key: $WLT_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
    "asset": {
      "displayName": "room.jpg",
      "url": "https://example.com/room.jpg"
    }
  }'
```

The platform fetches the URL once, during the request, and stores its own
copy. The URL must be reachable without credentials.

### Send inline bytes

```json
{
  "asset": {
    "displayName": "room.jpg",
    "base64": "<base64 data, or a data: URL>"
  }
}
```

The decoded file must be smaller than 10 MiB. For anything larger, upload the
file.

### Upload a file

An upload takes four requests. Three go to the API with your key. The file
itself goes to a signed upload URL without your key.

```mermaid
sequenceDiagram
  participant C as Your code
  participant A as Developer API
  participant S as Upload URL
  C->>A: 1. POST /assets
  A-->>C: id
  C->>A: 2. POST /assets/{id}:createUploadUrl
  A-->>C: uploadUrl, method, headers
  C->>S: 3. PUT the file
  C->>A: 4. POST /assets/{id}:completeUpload
  A-->>C: READY asset
```

1. Create the asset record.

   ```bash
   FILE=room.png

   ASSET_ID=$(curl --fail-with-body --silent --show-error \
     --request POST "$WLT_API_BASE_URL/assets" \
     --header "WLT-Api-Key: $WLT_API_KEY" \
     --header "Content-Type: application/json" \
     --data '{ "asset": { "displayName": "room.png" } }' \
     | jq -er '.id')
   ```

2. Request an upload URL. `contentType` and `contentLength` must match the
   file you send.

   ```bash
   curl --fail-with-body --silent --show-error \
     --request POST "$WLT_API_BASE_URL/assets/${ASSET_ID}:createUploadUrl" \
     --header "WLT-Api-Key: $WLT_API_KEY" \
     --header "Content-Type: application/json" \
     --data "{ \"contentType\": \"image/png\", \"contentLength\": $(wc -c < "$FILE") }" \
     > upload.json
   ```

3. Send the file to `uploadUrl` with the returned `method` and every returned
   header. Do not send `WLT-Api-Key`.

   ```bash
   jq -r '.headers | to_entries[] | "header = \"\(.key): \(.value)\""' upload.json \
     > upload-headers.txt

   curl --fail-with-body --silent --show-error \
     --request "$(jq -er '.method' upload.json)" \
     --config upload-headers.txt \
     --upload-file "$FILE" \
     "$(jq -er '.uploadUrl' upload.json)"
   ```

4. Complete the upload. The API checks that the file arrived, reads its type,
   size, and dimensions from the stored bytes, and returns the `READY` asset.

   ```bash
   curl --fail-with-body --silent --show-error \
     --request POST "$WLT_API_BASE_URL/assets/${ASSET_ID}:completeUpload" \
     --header "WLT-Api-Key: $WLT_API_KEY" \
     --header "Content-Type: application/json" \
     --data '{}'
   ```

An upload URL lasts 30 minutes and accepts one successful upload. If it expires
first, call `:createUploadUrl` again.

### Upload typed parts

A typed asset keeps several files that describe the same image under one ID,
such as its RGB, depth, and mask. Declare every part when you create the
asset:

```json
{
  "asset": {
    "displayName": "masked-view-01",
    "type": "image",
    "parts": [
      { "role": "rgb", "contentType": "image/png", "contentLength": 248901 },
      { "role": "mask", "contentType": "image/png", "contentLength": 18220 }
    ]
  }
}
```

The create response includes `uploads`, with one `url`, `method`, and
`headers` per part. Then:

1. Send each file to its part's `url`, the same way as step 3 above.
2. Call `:completeUpload` once, after every part is uploaded.

An `image` needs an `rgb` or a `depth` part. If an upload URL expires, call
`:createUploadUrls` for new ones. Pass `roles` to select parts, or leave it
empty for all of them.

## Download an asset

An asset record has no permanent download link. Create a short-lived one when
you need the bytes:

| You need                   | Call                | It can read                        | It lasts   |
| -------------------------- | ------------------- | ---------------------------------- | ---------- |
| One asset                  | `:createReadUrl`    | That asset                         | 15 minutes |
| Many assets in one project | `:createReadPrefix` | Every `READY` asset in the project | 1 hour     |

Fetch the result without `WLT-Api-Key`. Anyone who holds a read URL or a read
prefix can use it until it expires, so treat both as secrets. Each response
has the exact `expiresAt`.

### Download one asset

```bash
curl --fail-with-body --silent --show-error \
  --request POST "$WLT_API_BASE_URL/assets/${WLT_ASSET_ID}:createReadUrl" \
  --header "WLT-Api-Key: $WLT_API_KEY" \
  | jq -er '.readUrl' \
  | xargs curl --fail --output asset.bin
```

### Download many assets

One read prefix signs every asset in the project, so you do not need a request
per file. Build each download URL from three values, each used exactly as
returned:

```text
baseUrl + contentPath + "?" + signedQuery
```

| Value         | From            | Note                                             |
| ------------- | --------------- | ------------------------------------------------ |
| `baseUrl`     | The read prefix | Ends with `/`.                                   |
| `contentPath` | Each asset      | Already percent-encoded. Do not encode it again. |
| `signedQuery` | The read prefix | Has no leading `?`. Do not parse or edit it.     |

```bash
curl --fail-with-body --silent --show-error \
  --request POST "$WLT_API_BASE_URL/assets:createReadPrefix" \
  --header "WLT-Api-Key: $WLT_API_KEY" \
  > read-prefix.json

curl --fail-with-body --silent --show-error \
  --request GET "$WLT_API_BASE_URL/assets/$WLT_ASSET_ID" \
  --header "WLT-Api-Key: $WLT_API_KEY" \
  > asset.json

BASE_URL=$(jq -er '.baseUrl' read-prefix.json)
CONTENT_PATH=$(jq -er '.contentPath' asset.json)
SIGNED_QUERY=$(jq -er '.signedQuery' read-prefix.json)

curl --fail --output asset.bin \
  "${BASE_URL}${CONTENT_PATH}?${SIGNED_QUERY}"
```

The asset's `url` field is `baseUrl + contentPath` already joined. It grants no
access until you append `?` and `signedQuery`.

`contentPath` and `url` are null in three cases:

| Case                                  | What to do                                                                                                     |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| The asset is not `READY`              | Finish the upload first.                                                                                       |
| The asset is `transient`              | Use `:createReadUrl`. A transient asset is deleted soon after the operation that uses it finishes.             |
| The asset violates the content policy | It cannot be read. `:createReadUrl` returns `403` with code `CONTENT_POLICY`, and tasks refuse it as an input. |

## Use an asset in a task

Pass the asset's `id` wherever a task takes an asset:

```json
{
  "imageAsset": { "assetId": "asset_01jexample000000000000000" }
}
```

The asset must be `READY` and belong to the same project as the API key.

## Read task outputs

A task returns each output file with an `assetId` and a `url`:

```json
{
  "imageAsset": {
    "assetId": "asset_generated_view",
    "url": "https://example.com/generated-view.png"
  }
}
```

- `url` is a read URL that works for 24 hours. Download from it directly.
- `assetId` works until you delete the asset. Use it with `:createReadUrl`
  after the `url` expires.

To feed an output into the next task, send its `assetId`, not its `url`. A
`url` input is fetched and stored again as a new asset.

## List and delete

```bash
curl --fail-with-body --silent --show-error \
  "$WLT_API_BASE_URL/assets?state=READY&pageSize=50" \
  --header "WLT-Api-Key: $WLT_API_KEY"

curl --fail-with-body --silent --show-error \
  --request DELETE "$WLT_API_BASE_URL/assets/$WLT_ASSET_ID" \
  --header "WLT-Api-Key: $WLT_API_KEY"
```

List returns the newest assets first and never includes deleted ones. Without
a `state` filter it includes unfinished uploads, so pass `state=READY` for
assets you can use. You can also filter by `task`, `operation`, and `mimeType`
(for example `image/*`).

A page holds up to 200 assets. When `nextPageToken` is not empty, send it back
as `pageToken` with the same filters to get the next page.

A deleted asset cannot be restored through the API, and its ID cannot be used
again.

## Endpoints

| Reference                                               | Endpoint                                | Scope           |
| ------------------------------------------------------- | --------------------------------------- | --------------- |
| [Create asset](/api-reference/create-asset)             | `POST /assets`                          | `assets.create` |
| [Create upload URL](/api-reference/create-upload-url)   | `POST /assets/{asset}:createUploadUrl`  | `assets.create` |
| [Create upload URLs](/api-reference/create-upload-urls) | `POST /assets/{asset}:createUploadUrls` | `assets.create` |
| [Complete upload](/api-reference/complete-upload)       | `POST /assets/{asset}:completeUpload`   | `assets.create` |
| [Get asset](/api-reference/get-asset)                   | `GET /assets/{asset}`                   | `assets.read`   |
| [List assets](/api-reference/list-assets)               | `GET /assets`                           | `assets.read`   |
| [Create read URL](/api-reference/create-read-url)       | `POST /assets/{asset}:createReadUrl`    | `assets.read`   |
| [Create read prefix](/api-reference/create-read-prefix) | `POST /assets:createReadPrefix`         | `assets.read`   |
| [Delete asset](/api-reference/delete-asset)             | `DELETE /assets/{asset}`                | `assets.delete` |

[Authentication](/authentication) explains scopes.