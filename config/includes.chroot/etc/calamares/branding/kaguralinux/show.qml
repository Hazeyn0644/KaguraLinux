import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: presentation

    Timer {
        interval: 18000
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#c0c0c0"

            Row {
                anchors.fill: parent
                anchors.margins: 14
                spacing: 14

                Rectangle {
                    width: 170
                    height: parent.height
                    color: "#008080"
                    border.color: "#808080"
                    border.width: 2

                    Image {
                        source: "kagura-logo.png"
                        width: 112
                        height: 112
                        fillMode: Image.PreserveAspectFit
                        anchors.horizontalCenter: parent.horizontalCenter
                        anchors.top: parent.top
                        anchors.topMargin: 28
                    }

                    Text {
                        text: "KaguraLinux"
                        color: "#ffffff"
                        font.pixelSize: 22
                        font.bold: true
                        anchors.horizontalCenter: parent.horizontalCenter
                        anchors.bottom: parent.bottom
                        anchors.bottomMargin: 28
                    }
                }

                Rectangle {
                    width: parent.width - 184
                    height: parent.height
                    color: "#ffffff"
                    border.color: "#808080"
                    border.width: 2

                    Column {
                        anchors.fill: parent
                        anchors.margins: 22
                        spacing: 12

                        Text {
                            text: qsTr("Welcome to KaguraLinux Setup!")
                            font.family: "DejaVu Serif"
                            font.pixelSize: 22
                            font.bold: true
                            color: "#000000"
                        }

                        Rectangle { width: parent.width; height: 2; color: "#808080" }

                        Text {
                            width: parent.width
                            wrapMode: Text.WordWrap
                            font.pixelSize: 13
                            color: "#000000"
                            text: qsTr("KaguraLinux 1.2.1 (Osakitasann) brings classic 1990s Windows & Y2K ergonomics together with Debian 13 (Trixie) reliability.\n\n• Built for Core 2 Duo BIOS laptops through modern UEFI NVMe PCs\n• Bilingual Turkish (TR-Q) & English (US) setup and desktop\n• Keep idle memory around ~380–450 MB with zram & earlyoom")
                        }
                    }
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#c0c0c0"

            Row {
                anchors.fill: parent
                anchors.margins: 14
                spacing: 14

                Rectangle {
                    width: 170
                    height: parent.height
                    color: "#008080"
                    border.color: "#808080"
                    border.width: 2

                    Image {
                        source: "slide1.png"
                        width: 144
                        height: 144
                        fillMode: Image.PreserveAspectFit
                        anchors.centerIn: parent
                    }
                }

                Rectangle {
                    width: parent.width - 184
                    height: parent.height
                    color: "#ffffff"
                    border.color: "#808080"
                    border.width: 2

                    Column {
                        anchors.fill: parent
                        anchors.margins: 22
                        spacing: 12

                        Text {
                            text: qsTr("Classic Apps & Software Store")
                            font.family: "DejaVu Serif"
                            font.pixelSize: 22
                            font.bold: true
                            color: "#000000"
                        }

                        Rectangle { width: parent.width; height: 2; color: "#808080" }

                        Text {
                            width: parent.width
                            wrapMode: Text.WordWrap
                            font.pixelSize: 13
                            color: "#000000"
                            text: qsTr("• Kagura App Store: 61+ curated APT & Flathub apps plus live search\n• Custom Cairo Win95 pixel-art KaguraPaint & KaguraMines\n• Firefox ESR with KaguSearch Web 1.0 & classic Winamp Audacious\n• Seamless in-place updates through KaguraLinux Updater")
                        }
                    }
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#c0c0c0"

            Row {
                anchors.fill: parent
                anchors.margins: 14
                spacing: 14

                Rectangle {
                    width: 170
                    height: parent.height
                    color: "#008080"
                    border.color: "#808080"
                    border.width: 2

                    Image {
                        source: "kagura-logo.png"
                        width: 112
                        height: 112
                        fillMode: Image.PreserveAspectFit
                        anchors.centerIn: parent
                    }
                }

                Rectangle {
                    width: parent.width - 184
                    height: parent.height
                    color: "#ffffff"
                    border.color: "#808080"
                    border.width: 2

                    Column {
                        anchors.fill: parent
                        anchors.margins: 22
                        spacing: 12

                        Text {
                            text: qsTr("Finishing Installation...")
                            font.family: "DejaVu Serif"
                            font.pixelSize: 22
                            font.bold: true
                            color: "#000000"
                        }

                        Rectangle { width: parent.width; height: 2; color: "#808080" }

                        Text {
                            width: parent.width
                            wrapMode: Text.WordWrap
                            font.pixelSize: 13
                            color: "#000000"
                            text: qsTr("Your selected desktop profile and bootloaders are being configured automatically.\n\nCreated and maintained by Hamza Baybars Boyraz (Hazeyn0644).\nOfficial portal: https://hazeyn0644.github.io/KaguraLinux/")
                        }
                    }
                }
            }
        }
    }
}
