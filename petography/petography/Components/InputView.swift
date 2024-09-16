//
//  Input.swift
//  petography
//
//  Created by Arpi Mangasaryan on 9/12/24.
//

import SwiftUI

struct InputView: View{
    @Binding var text: String
    let title: String
    let placeholder: String
    var isValid = false
    
    var body: some View{
        VStack(alignment: .leading, spacing: 12){
                Text(title)
                .foregroundColor(Color(.darkGray))
                .fontWeight(.bold)
                .font(.system(size: 20)) 
                
            if isValid{
                SecureField(placeholder, text: $text)
                    .font(.system(size: 20))
            }else {
                TextField(placeholder, text: $text)
                    .font(.system(size: 20))
            }
            Divider()
        }
    }
}

struct InputView_Previews: PreviewProvider {
    static var previews: some View{
        InputView(text: .constant(""), title: "Username", placeholder: "petography")
    }
}
