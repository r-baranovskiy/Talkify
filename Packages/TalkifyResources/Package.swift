// swift-tools-version: 6.3
import PackageDescription

let package = Package(
    name: "TalkifyResources",
    defaultLocalization: "en",
    platforms: [.iOS(.v16)],
    products: [
        .library(
            name: "TalkifyResources",
            targets: ["TalkifyResources"]
        )
    ],
    targets: [
        .target(
            name: "TalkifyResources",
            resources: [.process("Resources")]
        )
    ],
    swiftLanguageModes: [.v6]
)
