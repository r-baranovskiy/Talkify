import SwiftUI
import TalkifyResources

struct ContentView: View
{
    let sex = 1
    var body: some View {
        VStack {
            Image(systemName: "globe")
                .imageScale(.large)
                .foregroundStyle(.tint)
            Text(L10n.helloWorld)
        }
        .padding()
    }

    func sexfsf(){
        print("")
    }
}

#Preview {
    ContentView()
}
